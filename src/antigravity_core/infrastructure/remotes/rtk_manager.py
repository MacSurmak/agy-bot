"""User-space RTK installer and periodic updater (zero sudo, atomic binary swap)."""

import asyncio
import contextlib
from dataclasses import dataclass
from datetime import UTC, datetime
import json
import os
import time
from typing import Final
import urllib.request

from loguru import logger

from antigravity_core.domain.enums import HostArch, RtkPolicy
from antigravity_core.domain.models import RemoteHost
from antigravity_core.infrastructure.database.repositories import RemoteHostRepository
from antigravity_core.infrastructure.remotes.ssh_probe import (
    SshProbeTarget,
    probe_single_host,
)

_RTK_RELEASES_API_URL: Final[str] = (
    "https://api.github.com/repos/rtk-ai/rtk/releases/latest"
)
_RTK_USER_AGENT: Final[str] = "antigravity-core-rtk-manager/2.0"
_LATEST_VERSION_TTL_SEC: Final[float] = 86400.0
_GITHUB_HTTP_TIMEOUT_SEC: Final[float] = 10.0
_SSH_INSTALL_TIMEOUT_SEC: Final[float] = 60.0
_SSH_CONNECT_TIMEOUT_SEC: Final[int] = 5
_WEEKLY_UPDATE_INTERVAL_SEC: Final[float] = 604800.0
_BATCH_CONCURRENCY: Final[int] = 6


@dataclass(frozen=True, slots=True)
class RtkUpdateReceipt:
    """Structured outcome for an RTK install or update attempt on one host."""

    alias: str
    updated: bool
    previous_version: str | None
    current_version: str | None
    detail: str


def _fetch_latest_rtk_release_sync() -> str:
    req = urllib.request.Request(
        _RTK_RELEASES_API_URL,
        headers={"User-Agent": _RTK_USER_AGENT, "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=_GITHUB_HTTP_TIMEOUT_SEC) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, dict) or "tag_name" not in payload:
        raise ValueError("GitHub releases API response missing 'tag_name'.")
    tag = str(payload["tag_name"]).strip().lstrip("v")
    if not tag:
        raise ValueError("GitHub releases API returned empty 'tag_name'.")
    return tag


def _build_remote_install_script(arch: HostArch) -> str:
    if arch == HostArch.X86_64:
        target_triple = "x86_64-unknown-linux-musl"
    elif arch == HostArch.AARCH64:
        target_triple = "aarch64-unknown-linux-gnu"
    else:
        raise ValueError(f"Unsupported architecture for RTK binary: {arch.value}")

    return (
        "set -eu; "
        'TMPDIR="$(mktemp -d)"; '
        'trap \'rm -rf "$TMPDIR"\' EXIT; '
        'mkdir -p "$HOME/.local/bin"; '
        f'URL="https://github.com/rtk-ai/rtk/releases/latest/download/rtk-{target_triple}.tar.gz"; '
        'curl -fsSL "$URL" -o "$TMPDIR/rtk.tar.gz"; '
        'tar -xzf "$TMPDIR/rtk.tar.gz" -C "$TMPDIR"; '
        'BIN="$(find "$TMPDIR" -maxdepth 3 -type f -name rtk | head -n 1)"; '
        'test -n "$BIN"; '
        'chmod 755 "$BIN"; '
        'mv -f "$BIN" "$HOME/.local/bin/rtk"; '
        '"$HOME/.local/bin/rtk" --version | head -n 1'
    )


def _extract_version_token(raw_out: str) -> str:
    for token in raw_out.strip().split():
        candidate = token.lstrip("v")
        if candidate and candidate[0].isdigit() and "." in candidate:
            return candidate
    return raw_out.strip()


class RtkManager:
    """Installs and periodically updates user-space RTK binaries across managed hosts."""

    def __init__(
        self,
        host_repo: RemoteHostRepository,
        default_private_key_path: str,
    ) -> None:
        self._host_repo = host_repo
        self._default_key_path = default_private_key_path
        self._cached_latest: tuple[float, str] | None = None
        self._periodic_task: asyncio.Task[None] | None = None

    @property
    def default_private_key_path(self) -> str:
        return self._default_key_path

    def start_periodic_updater(self) -> None:
        """Starts the weekly background RTK update loop with explicit failure logging."""
        if self._periodic_task is not None and not self._periodic_task.done():
            return
        self._periodic_task = asyncio.create_task(self._weekly_update_loop())
        self._periodic_task.add_done_callback(self._log_task_completion)

    async def stop_periodic_updater(self) -> None:
        """Stops the periodic RTK updater cleanly on service shutdown."""
        if self._periodic_task is None:
            return
        self._periodic_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await self._periodic_task
        self._periodic_task = None

    @staticmethod
    def _log_task_completion(task: asyncio.Task[None]) -> None:
        if task.cancelled():
            return
        exc = task.exception()
        if exc is not None:
            logger.opt(exception=exc).error("Periodic RTK updater task terminated with error")

    async def _weekly_update_loop(self) -> None:
        while True:
            await asyncio.sleep(_WEEKLY_UPDATE_INTERVAL_SEC)
            env = dict(os.environ)
            await self.update_outdated_hosts_batch(
                private_key_path=self._default_key_path,
                env=env,
                max_concurrency=_BATCH_CONCURRENCY,
            )

    async def get_latest_version(self, force_refresh: bool) -> str:
        """Returns latest upstream RTK version with 24-hour in-memory TTL cache."""
        if not force_refresh and self._cached_latest is not None:
            ts, ver = self._cached_latest
            if (time.monotonic() - ts) < _LATEST_VERSION_TTL_SEC:
                return ver
        latest = await asyncio.to_thread(_fetch_latest_rtk_release_sync)
        self._cached_latest = (time.monotonic(), latest)
        return latest

    async def probe_and_ensure_latest_rtk(
        self,
        host: RemoteHost,
        private_key_path: str,
        env: dict[str, str],
        force_install: bool,
    ) -> RtkUpdateReceipt:
        """Probes host capabilities, updates DB metadata, and installs/updates RTK in user-space."""
        target = SshProbeTarget(
            alias=host.alias,
            hostname_or_ip=host.hostname_or_ip,
            ssh_port=host.ssh_port,
            ssh_user=host.ssh_user,
            private_key_path=private_key_path,
            jump_host=host.jump_host,
        )
        probe = await probe_single_host(target, env)
        now = datetime.now(tz=UTC)
        if not probe.auth_ok:
            return RtkUpdateReceipt(
                alias=host.alias,
                updated=False,
                previous_version=host.rtk_version,
                current_version=host.rtk_version,
                detail=probe.detail,
            )

        await self._host_repo.update_host_capabilities(
            alias=host.alias,
            privilege_mode=probe.privilege_mode,
            arch=probe.arch,
            rtk_version=probe.rtk_version,
            rtk_checked_at=now,
        )

        if host.rtk_policy == RtkPolicy.DISABLED:
            return RtkUpdateReceipt(
                alias=host.alias,
                updated=False,
                previous_version=probe.rtk_version,
                current_version=probe.rtk_version,
                detail="RTK policy disabled for host",
            )

        if probe.arch == HostArch.UNSUPPORTED:
            return RtkUpdateReceipt(
                alias=host.alias,
                updated=False,
                previous_version=probe.rtk_version,
                current_version=probe.rtk_version,
                detail="Unsupported host CPU architecture",
            )

        latest = await self.get_latest_version(force_refresh=False)
        if not force_install and probe.rtk_version == latest:
            return RtkUpdateReceipt(
                alias=host.alias,
                updated=False,
                previous_version=probe.rtk_version,
                current_version=probe.rtk_version,
                detail=f"Up to date (v{latest})",
            )

        installed_ver = await self._install_user_space_rtk(target, probe.arch, env)
        await self._host_repo.update_host_capabilities(
            alias=host.alias,
            privilege_mode=probe.privilege_mode,
            arch=probe.arch,
            rtk_version=installed_ver,
            rtk_checked_at=datetime.now(tz=UTC),
        )
        return RtkUpdateReceipt(
            alias=host.alias,
            updated=True,
            previous_version=probe.rtk_version,
            current_version=installed_ver,
            detail=f"Installed RTK v{installed_ver}",
        )

    async def update_outdated_hosts_batch(
        self,
        private_key_path: str,
        env: dict[str, str],
        max_concurrency: int,
    ) -> list[RtkUpdateReceipt]:
        """Checks all managed hosts in parallel and updates any outdated RTK installations."""
        hosts = await self._host_repo.list_hosts()
        managed = [h for h in hosts if h.rtk_policy == RtkPolicy.MANAGED]
        if not managed:
            return []

        await self.get_latest_version(force_refresh=True)
        sem = asyncio.Semaphore(max(1, max_concurrency))

        async def _bounded_update(h: RemoteHost) -> RtkUpdateReceipt:
            async with sem:
                return await self.probe_and_ensure_latest_rtk(
                    host=h,
                    private_key_path=private_key_path,
                    env=env,
                    force_install=False,
                )

        receipts = list(await asyncio.gather(*(_bounded_update(h) for h in managed)))
        updated_cnt = sum(1 for r in receipts if r.updated)
        logger.info(
            "Batch RTK update sweep complete: checked={} updated={}",
            len(receipts),
            updated_cnt,
        )
        return receipts

    async def _install_user_space_rtk(
        self,
        target: SshProbeTarget,
        arch: HostArch,
        env: dict[str, str],
    ) -> str:
        script = _build_remote_install_script(arch)
        cmd: list[str] = [
            "ssh",
            "-o",
            "BatchMode=yes",
            "-o",
            f"ConnectTimeout={_SSH_CONNECT_TIMEOUT_SEC}",
            "-o",
            "StrictHostKeyChecking=accept-new",
            "-o",
            "IdentitiesOnly=yes",
            "-i",
            target.private_key_path,
            "-p",
            str(target.ssh_port),
        ]
        if target.jump_host is not None and target.jump_host.strip():
            cmd.extend(["-J", target.jump_host.strip()])
        cmd.extend([f"{target.ssh_user}@{target.hostname_or_ip}", script])

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(),
                timeout=_SSH_INSTALL_TIMEOUT_SEC,
            )
        except TimeoutError as exc:
            proc.kill()
            await proc.wait()
            raise RuntimeError(f"RTK install timed out on {target.alias}") from exc

        if proc.returncode != 0:
            err_txt = stderr_b.decode("utf-8", errors="replace").strip()
            raise RuntimeError(
                f"RTK install failed on {target.alias} (code {proc.returncode}): {err_txt[:240]}"
            )
        return _extract_version_token(stdout_b.decode("utf-8", errors="replace"))
