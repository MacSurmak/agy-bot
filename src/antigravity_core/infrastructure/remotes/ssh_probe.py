"""Non-interactive read-only SSH capability probe for hardened remote hosts."""

import asyncio
from dataclasses import dataclass
from typing import Final

from antigravity_core.domain.enums import HostArch, HostPrivilegeMode

_SSH_CONNECT_TIMEOUT_SEC: Final[int] = 5
_SSH_PROBE_EXEC_TIMEOUT_SEC: Final[float] = 12.0
_PROBE_SCRIPT: Final[str] = (
    'UID_VAL="$(id -u)"; '
    'ARCH_VAL="$(uname -m)"; '
    'if [ "$UID_VAL" = "0" ]; then PRIV="root_direct"; '
    'elif command -v sudo >/dev/null 2>&1; then '
    '  if sudo -n true >/dev/null 2>&1; then PRIV="sudo_nopasswd"; else PRIV="sudo_password"; fi; '
    'else PRIV="unprivileged_only"; fi; '
    'RTK_BIN=""; '
    'if [ -x "$HOME/.local/bin/rtk" ]; then RTK_BIN="$HOME/.local/bin/rtk"; '
    'elif command -v rtk >/dev/null 2>&1; then RTK_BIN="$(command -v rtk)"; fi; '
    'RTK_VER="none"; '
    'if [ -n "$RTK_BIN" ]; then RTK_VER="$("$RTK_BIN" --version 2>/dev/null | head -n 1 || echo unknown)"; fi; '
    'printf "PRIV=%s\\nARCH=%s\\nRTK=%s\\n" "$PRIV" "$ARCH_VAL" "$RTK_VER"'
)


@dataclass(frozen=True, slots=True)
class SshProbeTarget:
    """Immutable target descriptor for non-interactive SSH probing."""

    alias: str
    hostname_or_ip: str
    ssh_port: int
    ssh_user: str
    private_key_path: str
    jump_host: str | None


@dataclass(frozen=True, slots=True)
class HostProbeResult:
    """Structured receipt returned by a single non-interactive SSH probe."""

    alias: str
    reachable: bool
    auth_ok: bool
    privilege_mode: HostPrivilegeMode
    arch: HostArch
    rtk_version: str | None
    detail: str


def _parse_arch(raw_arch: str) -> HostArch:
    cleaned = raw_arch.strip().lower()
    if cleaned in ("x86_64", "amd64"):
        return HostArch.X86_64
    if cleaned in ("aarch64", "arm64"):
        return HostArch.AARCH64
    return HostArch.UNSUPPORTED


def _parse_privilege(raw_priv: str) -> HostPrivilegeMode:
    cleaned = raw_priv.strip().lower()
    if cleaned == HostPrivilegeMode.ROOT_DIRECT.value:
        return HostPrivilegeMode.ROOT_DIRECT
    if cleaned == HostPrivilegeMode.SUDO_NOPASSWD.value:
        return HostPrivilegeMode.SUDO_NOPASSWD
    if cleaned == HostPrivilegeMode.SUDO_PASSWORD.value:
        return HostPrivilegeMode.SUDO_PASSWORD
    return HostPrivilegeMode.UNPRIVILEGED_ONLY


def _parse_rtk_version(raw_rtk: str) -> str | None:
    cleaned = raw_rtk.strip()
    if not cleaned or cleaned.lower() in ("none", "unknown"):
        return None
    for token in cleaned.split():
        candidate = token.lstrip("v")
        if candidate and candidate[0].isdigit() and "." in candidate:
            return candidate
    return cleaned


def _build_ssh_base_cmd(target: SshProbeTarget) -> list[str]:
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
    cmd.append(f"{target.ssh_user}@{target.hostname_or_ip}")
    return cmd


async def probe_single_host(
    target: SshProbeTarget,
    env: dict[str, str],
) -> HostProbeResult:
    """Executes one non-interactive SSH capability probe without password prompts."""
    cmd = [*_build_ssh_base_cmd(target), _PROBE_SCRIPT]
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
            timeout=_SSH_PROBE_EXEC_TIMEOUT_SEC,
        )
    except TimeoutError as exc:
        proc.kill()
        await proc.wait()
        raise TimeoutError(f"SSH probe timed out for {target.alias}") from exc

    stdout_txt = stdout_b.decode("utf-8", errors="replace").strip()
    stderr_txt = stderr_b.decode("utf-8", errors="replace").strip()
    if proc.returncode != 0:
        auth_denied = "permission denied" in stderr_txt.lower()
        return HostProbeResult(
            alias=target.alias,
            reachable=auth_denied,
            auth_ok=False,
            privilege_mode=HostPrivilegeMode.UNPRIVILEGED_ONLY,
            arch=HostArch.UNSUPPORTED,
            rtk_version=None,
            detail=stderr_txt[:220] if stderr_txt else f"SSH exit {proc.returncode}",
        )

    kv: dict[str, str] = {}
    for line in stdout_txt.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            kv[k.strip()] = v.strip()

    raw_priv = kv["PRIV"] if "PRIV" in kv else "unprivileged_only"
    raw_arch = kv["ARCH"] if "ARCH" in kv else "unsupported"
    raw_rtk = kv["RTK"] if "RTK" in kv else "none"
    return HostProbeResult(
        alias=target.alias,
        reachable=True,
        auth_ok=True,
        privilege_mode=_parse_privilege(raw_priv),
        arch=_parse_arch(raw_arch),
        rtk_version=_parse_rtk_version(raw_rtk),
        detail="OK",
    )


async def probe_hosts_batch(
    targets: list[SshProbeTarget],
    env: dict[str, str],
    max_concurrency: int,
) -> list[HostProbeResult]:
    """Probes multiple remote hosts concurrently with bounded semaphore parallelism."""
    sem = asyncio.Semaphore(max(1, max_concurrency))

    async def _bounded_probe(target: SshProbeTarget) -> HostProbeResult:
        async with sem:
            return await probe_single_host(target, env)

    results = await asyncio.gather(*(_bounded_probe(t) for t in targets))
    return list(results)
