"""Dedicated instant DB-backed host card and batch RTK UI controller (100% UiLexicon)."""

import asyncio
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
import os
from typing import Final

from telethon import events
from telethon.tl.custom import Button

from antigravity_core.config.static_config import StaticConfig
from antigravity_core.domain.enums import HostArch, HostPrivilegeMode, RtkPolicy
from antigravity_core.domain.models import RemoteHost
from antigravity_core.infrastructure.agy_runtime.environment_bootstrap import (
    AgyEnvironmentBootstrapper,
)
from antigravity_core.infrastructure.crypto.fernet_vault import FernetVault
from antigravity_core.infrastructure.database.repositories import (
    RemoteHostRepository,
    SshCredentialRepository,
    SshIdentityRepository,
)
from antigravity_core.infrastructure.remotes.rtk_manager import RtkManager
from antigravity_core.infrastructure.remotes.ssh_probe import (
    HostProbeResult,
    SshProbeTarget,
    probe_hosts_batch,
)
from antigravity_core.infrastructure.remotes.sshfs_mount_mgr import RemoteMountManager
from antigravity_core.lexicon import UiLexicon
from antigravity_core.presentation.formatters import (
    RICH_SPACER_MENU,
    format_wide_header_block,
)

_RTK_BATCH_CONCURRENCY: Final[int] = 6
_DEFAULT_SSH_PORT: Final[int] = 22
_MIN_IDENTITY_TOKENS: Final[int] = 2
_MAX_IDENTITY_TOKENS: Final[int] = 3
_MIN_HOST_LINE_TOKENS: Final[int] = 2
_HOST_LINE_WITH_PORT_TOKENS: Final[int] = 3
_HOST_LINE_WITH_JUMP_TOKENS: Final[int] = 4


class HostsPanelUI:
    """Handles instant DB-backed host cards, SSH identities, batch host import, and RTK updates."""

    def __init__(
        self,
        static_config: StaticConfig,
        bootstrapper: AgyEnvironmentBootstrapper,
        vault: FernetVault,
        host_repo: RemoteHostRepository,
        identity_repo: SshIdentityRepository,
        cred_repo: SshCredentialRepository,
        mount_mgr: RemoteMountManager,
        rtk_manager: RtkManager,
        safe_edit_cb: Callable[
            [events.CallbackQuery.Event, str, list[list[Button]] | None],
            Awaitable[None],
        ],
        enter_input_mode_cb: Callable[[str, str | None], None],
    ) -> None:
        self._cfg = static_config
        self._bootstrapper = bootstrapper
        self._vault = vault
        self._host_repo = host_repo
        self._identity_repo = identity_repo
        self._cred_repo = cred_repo
        self._mount_mgr = mount_mgr
        self._rtk_manager = rtk_manager
        self._safe_edit = safe_edit_cb
        self._enter_input_mode = enter_input_mode_cb

    async def _find_host_cred_key(self, host: RemoteHost) -> str | None:
        key_alias = f"{host.ssh_user}@{host.alias}:{host.ssh_port}"
        if await self._cred_repo.get_credential(key_alias) is not None:
            return key_alias
        key_ip = f"{host.ssh_user}@{host.hostname_or_ip}:{host.ssh_port}"
        if await self._cred_repo.get_credential(key_ip) is not None:
            return key_ip
        return None

    async def _resolve_private_key_path(self, host: RemoteHost) -> str:
        if host.identity_id is not None:
            identity = await self._identity_repo.get_by_id(host.identity_id)
            if identity is not None:
                return identity.private_key_path
        return self._rtk_manager.default_private_key_path

    def build_host_card(
        self,
        lex: UiLexicon,
        host: RemoteHost,
        status_line: str,
        cred_key_to_reset: str | None,
    ) -> tuple[str, list[list[Button]]]:
        """Builds an instant DB-backed host card strictly from UiLexicon."""
        route_note = f" via {host.jump_host}" if host.jump_host else ""
        if host.rtk_version is not None:
            rtk_badge = lex.cp_host_rtk_installed.format(version=host.rtk_version)
        elif host.rtk_policy == RtkPolicy.DISABLED:
            rtk_badge = lex.cp_host_rtk_disabled
        else:
            rtk_badge = lex.cp_host_rtk_missing

        sudo_badge = (
            lex.cp_host_sudo_auto_badge
            if host.sudo_auto_approve
            else lex.cp_host_sudo_prompt_badge
        )
        body = lex.cp_host_card_body.format(
            target=f"{host.ssh_user}@{host.hostname_or_ip}:{host.ssh_port}{route_note}",
            privilege_mode=host.privilege_mode.value,
            sudo_badge=sudo_badge,
            arch=host.arch.value,
            rtk_policy=host.rtk_policy.value,
            rtk_badge=rtk_badge,
            status_line=f"\n\n{status_line}" if status_line else "",
        )
        text = (
            format_wide_header_block(lex.cp_host_tools_title.format(alias=host.alias))
            + "\n\n"
            + body
            + f"\n{RICH_SPACER_MENU}\n\n---\n*📄 hosts/infra-{host.alias}.md*"
        )
        rows: list[list[Button]] = []
        if host.arch != HostArch.UNSUPPORTED:
            rows.append(
                [
                    Button.inline(
                        lex.btn_cp_host_probe_rtk,
                        f"cp:host_inst:{host.alias}:rtk".encode("utf-8"),
                    )
                ]
            )
        policy_row: list[Button] = []
        if host.privilege_mode not in (
            HostPrivilegeMode.ROOT_DIRECT,
            HostPrivilegeMode.UNPRIVILEGED_ONLY,
        ):
            policy_row.append(
                Button.inline(
                    lex.btn_cp_host_sudo_toggle.format(sudo_badge=sudo_badge),
                    f"cp:host_sudo_toggle:{host.alias}".encode("utf-8"),
                )
            )
        if host.arch != HostArch.UNSUPPORTED:
            policy_row.append(
                Button.inline(
                    lex.btn_cp_host_rtk_toggle.format(rtk_policy=host.rtk_policy.value),
                    f"cp:host_rtk_toggle:{host.alias}".encode("utf-8"),
                )
            )
        if policy_row:
            rows.append(policy_row)
        mgmt_row: list[Button] = [
            Button.inline(
                lex.btn_cp_host_sync_passport,
                f"cp:host_sync:{host.alias}".encode("utf-8"),
            )
        ]
        if cred_key_to_reset is not None:
            mgmt_row.append(
                Button.inline(
                    lex.btn_cp_reset_host_pass.format(label=host.alias),
                    f"cp:del_cred:{cred_key_to_reset}".encode("utf-8"),
                )
            )
        rows.append(mgmt_row)
        rows.append(
            [
                Button.inline(
                    lex.btn_cp_delete_host.format(alias=host.alias),
                    f"cp:del_host:{host.alias}".encode("utf-8"),
                ),
                Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts"),
            ]
        )
        return text, rows

    async def handle_callback(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        data_str: str,
        pending_onboarding: dict[str, asyncio.Future[None]],
    ) -> None:
        """Dispatches host cards, SSH identities, batch import, and batch RTK callbacks."""
        if data_str.startswith(("cp:id_", "cp:hosts_batch")):
            await self._handle_identity_or_batch_callback(event, lex, data_str)
            return
        if data_str == "cp:hosts_rtk_update_all":
            await self._handle_batch_rtk_update(event, lex)
            return
        if data_str.startswith("cp:host_done:"):
            await self._handle_onboarding_done(event, lex, data_str, pending_onboarding)
            return
        if data_str.startswith(("cp:host_view:", "cp:host_tools:")):
            await self._render_host_view(event, lex, data_str.split(":", 2)[2], "")
            return
        if data_str.startswith("cp:host_sudo_toggle:"):
            await self._handle_sudo_toggle(event, lex, data_str.split(":", 2)[2])
            return
        if data_str.startswith("cp:host_rtk_toggle:"):
            await self._handle_rtk_toggle(event, lex, data_str.split(":", 2)[2])
            return
        if data_str.startswith("cp:host_sync:"):
            await self._handle_host_sync(event, lex, data_str.split(":", 2)[2])
            return
        if data_str.startswith("cp:host_inst:"):
            _, _, alias, _tool_key = data_str.split(":", 3)
            await self._handle_single_rtk_update(event, lex, alias)
            return
        if data_str.startswith("cp:host_inst_ob:"):
            _, _, _req_id, alias, _tool_key = data_str.split(":", 4)
            await self._handle_single_rtk_update(event, lex, alias)

    async def _handle_identity_or_batch_callback(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        data_str: str,
    ) -> None:
        if data_str == "cp:id_menu":
            await self._render_identities_menu(event, lex, "")
            return
        if data_str == "cp:id_add":
            self._enter_input_mode("await_identity_input", None)
            await self._safe_edit(
                event,
                format_wide_header_block(lex.cp_id_menu_title)
                + "\n\n"
                + lex.cp_id_add_prompt
                + f"\n{RICH_SPACER_MENU}",
                [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:id_menu")]],
            )
            return
        if data_str.startswith("cp:id_del:"):
            slug = data_str.split(":", 2)[2]
            await self._identity_repo.delete_identity(slug)
            await self._render_identities_menu(
                event, lex, lex.cp_id_deleted.format(slug=slug)
            )
            return
        if data_str == "cp:hosts_batch_add":
            await self._render_batch_identity_picker(event, lex)
            return
        if data_str.startswith("cp:hosts_batch_id:"):
            slug = data_str.split(":", 2)[2]
            identity = await self._identity_repo.get_by_slug(slug)
            if identity is None:
                await self._render_batch_identity_picker(event, lex)
                return
            self._enter_input_mode("await_batch_hosts_input", slug)
            await self._safe_edit(
                event,
                format_wide_header_block(lex.cp_batch_pick_id_title)
                + "\n\n"
                + lex.cp_batch_input_prompt.format(
                    slug=identity.slug, username=identity.username
                )
                + f"\n{RICH_SPACER_MENU}",
                [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")]],
            )

    async def _handle_onboarding_done(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        data_str: str,
        pending_onboarding: dict[str, asyncio.Future[None]],
    ) -> None:
        _, _, req_id, alias = data_str.split(":", 3)
        fut = pending_onboarding.pop(req_id, None)
        if fut is not None and not fut.done():
            fut.set_result(None)
        await self._safe_edit(
            event,
            lex.cp_host_tools_onboarding_done.format(alias=alias),
            None,
        )

    async def _render_host_view(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        alias: str,
        status_line: str,
    ) -> None:
        host = await self._host_repo.get_by_alias(alias)
        if host is None:
            return
        cred_key = await self._find_host_cred_key(host)
        text, buttons = self.build_host_card(lex, host, status_line, cred_key)
        await self._safe_edit(event, text, buttons)

    async def _handle_sudo_toggle(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        alias: str,
    ) -> None:
        host = await self._host_repo.get_by_alias(alias)
        if host is None:
            return
        updated = await self._host_repo.set_sudo_auto_approve(
            alias, not host.sudo_auto_approve
        )
        cred_key = await self._find_host_cred_key(updated)
        text, buttons = self.build_host_card(lex, updated, "", cred_key)
        await self._safe_edit(event, text, buttons)

    async def _handle_rtk_toggle(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        alias: str,
    ) -> None:
        host = await self._host_repo.get_by_alias(alias)
        if host is None:
            return
        next_policy = (
            RtkPolicy.DISABLED
            if host.rtk_policy == RtkPolicy.MANAGED
            else RtkPolicy.MANAGED
        )
        updated = await self._host_repo.set_rtk_policy(alias, next_policy)
        cred_key = await self._find_host_cred_key(updated)
        text, buttons = self.build_host_card(lex, updated, "", cred_key)
        await self._safe_edit(event, text, buttons)

    async def _handle_host_sync(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        alias: str,
    ) -> None:
        host = await self._host_repo.get_by_alias(alias)
        if host is None:
            await event.answer()
            return
        await event.answer(lex.cp_toast_host_probing)
        await self._mount_mgr.sync_host_telemetry_and_rules(host)
        banner = lex.cp_host_tools_install_ok.format(detail=lex.cp_toast_host_sync_done)
        await self._render_host_view(event, lex, alias, banner)

    async def _handle_single_rtk_update(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        alias: str,
    ) -> None:
        host = await self._host_repo.get_by_alias(alias)
        if host is None:
            await event.answer()
            return
        await event.answer(lex.cp_toast_host_installing)
        key_path = await self._resolve_private_key_path(host)
        receipt = await self._rtk_manager.probe_and_ensure_latest_rtk(
            host=host,
            private_key_path=key_path,
            env=dict(os.environ),
            force_install=False,
        )
        banner = (
            lex.cp_host_tools_install_ok.format(detail=receipt.detail)
            if receipt.current_version is not None or receipt.updated
            else lex.cp_host_tools_install_fail.format(detail=receipt.detail)
        )
        await self._render_host_view(event, lex, alias, banner)

    async def _handle_batch_rtk_update(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
    ) -> None:
        await event.answer(lex.cp_toast_rtk_batch_started)
        receipts = await self._rtk_manager.update_outdated_hosts_batch(
            private_key_path=self._rtk_manager.default_private_key_path,
            env=dict(os.environ),
            max_concurrency=_RTK_BATCH_CONCURRENCY,
        )
        updated_cnt = sum(1 for r in receipts if r.updated)
        summary = lex.cp_rtk_batch_summary.format(
            checked=len(receipts),
            updated=updated_cnt,
        )
        await self._safe_edit(
            event,
            format_wide_header_block(lex.cp_hosts_menu_title)
            + "\n\n"
            + summary
            + f"\n{RICH_SPACER_MENU}",
            [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")]],
        )

    async def _render_identities_menu(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
        banner: str,
    ) -> None:
        identities = await self._identity_repo.list_identities()
        lines: list[str] = [format_wide_header_block(lex.cp_id_menu_title), ""]
        if banner:
            lines.extend([banner, ""])
        rows: list[list[Button]] = []
        if not identities:
            lines.append(lex.cp_id_menu_empty)
        else:
            for ident in identities:
                sudo_state = (
                    lex.cp_id_sudo_set
                    if ident.default_sudo_password_enc is not None
                    else lex.cp_id_sudo_unset
                )
                lines.append(
                    lex.cp_id_row_line.format(
                        slug=ident.slug,
                        username=ident.username,
                        sudo_state=sudo_state,
                    )
                )
                rows.append(
                    [
                        Button.inline(
                            lex.btn_cp_id_delete.format(slug=ident.slug),
                            f"cp:id_del:{ident.slug}".encode("utf-8"),
                        )
                    ]
                )
        lines.append(RICH_SPACER_MENU)
        rows.append([Button.inline(lex.btn_cp_id_add, b"cp:id_add")])
        rows.append([Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")])
        await self._safe_edit(event, "\n".join(lines), rows)

    async def _render_batch_identity_picker(
        self,
        event: events.CallbackQuery.Event,
        lex: UiLexicon,
    ) -> None:
        identities = await self._identity_repo.list_identities()
        lines: list[str] = [format_wide_header_block(lex.cp_batch_pick_id_title), ""]
        rows: list[list[Button]] = []
        if not identities:
            lines.append(lex.cp_batch_no_identities)
            rows.append([Button.inline(lex.btn_cp_id_add, b"cp:id_add")])
        else:
            for ident in identities:
                rows.append(
                    [
                        Button.inline(
                            f"👤 {ident.slug} ({ident.username})",
                            f"cp:hosts_batch_id:{ident.slug}".encode("utf-8"),
                        )
                    ]
                )
        lines.append(RICH_SPACER_MENU)
        rows.append([Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")])
        await self._safe_edit(event, "\n".join(lines), rows)

    async def process_identity_input(
        self, lex: UiLexicon, raw_text: str
    ) -> tuple[str, list[list[Button]]]:
        """Parses `slug username [sudo_password]` and upserts an SshIdentity."""
        parts = raw_text.strip().split(maxsplit=2)
        if len(parts) < _MIN_IDENTITY_TOKENS:
            return (
                format_wide_header_block(lex.cp_id_menu_title)
                + "\n\n"
                + lex.cp_id_invalid_format
                + f"\n{RICH_SPACER_MENU}",
                [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:id_menu")]],
            )
        slug = parts[0].strip().lower()
        username = parts[1].strip()
        sudo_enc = (
            self._vault.encrypt_text(parts[2].strip())
            if len(parts) == _MAX_IDENTITY_TOKENS and parts[2].strip()
            else None
        )
        await self._identity_repo.upsert_identity(
            slug=slug,
            username=username,
            private_key_path=self._rtk_manager.default_private_key_path,
            default_sudo_password_enc=sudo_enc,
        )
        return (
            format_wide_header_block(lex.cp_id_menu_title)
            + "\n\n"
            + lex.cp_id_saved_ok.format(slug=slug, username=username)
            + f"\n{RICH_SPACER_MENU}",
            [
                [Button.inline(lex.btn_cp_ssh_identities, b"cp:id_menu")],
                [Button.inline(lex.btn_cp_hosts_batch_add, b"cp:hosts_batch_add")],
                [Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")],
            ],
        )

    @staticmethod
    def parse_batch_host_lines(
        raw_text: str, username: str, private_key_path: str
    ) -> list[SshProbeTarget]:
        """Parses lines of `alias hostname [port] [jump_host]` into SshProbeTarget objects."""
        targets: list[SshProbeTarget] = []
        for raw_line in raw_text.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < _MIN_HOST_LINE_TOKENS:
                continue
            alias = parts[0].strip()
            hostname = parts[1].strip()
            port = _DEFAULT_SSH_PORT
            jump_host: str | None = None
            if len(parts) >= _HOST_LINE_WITH_PORT_TOKENS:
                if parts[2].isdigit():
                    port = int(parts[2])
                    if len(parts) >= _HOST_LINE_WITH_JUMP_TOKENS:
                        jump_host = parts[3].strip()
                else:
                    jump_host = parts[2].strip()
            targets.append(
                SshProbeTarget(
                    alias=alias,
                    hostname_or_ip=hostname,
                    ssh_port=port,
                    ssh_user=username,
                    private_key_path=private_key_path,
                    jump_host=jump_host,
                )
            )
        return targets

    async def _persist_probed_host(
        self,
        target: SshProbeTarget,
        res: HostProbeResult,
        identity_id: int,
        env: dict[str, str],
    ) -> RemoteHost:
        rule_path = str(
            (self._cfg.paths.hosts_passports_dir / f"infra-{target.alias}.md").resolve()
        )
        local_mount = str(
            (self._cfg.paths.remotes_mount_dir / target.alias).resolve()
        )
        host = await self._host_repo.upsert_host(
            alias=target.alias,
            hostname_or_ip=target.hostname_or_ip,
            ssh_port=target.ssh_port,
            ssh_user=target.ssh_user,
            remote_root_path="/",
            local_mount_path=local_mount,
            rule_file_path=rule_path,
            auto_mount_enabled=False,
            jump_host=target.jump_host,
        )
        host = await self._host_repo.set_host_identity(host.alias, identity_id)
        host = await self._host_repo.update_host_capabilities(
            alias=host.alias,
            privilege_mode=res.privilege_mode,
            arch=res.arch,
            rtk_version=res.rtk_version,
            rtk_checked_at=datetime.now(tz=UTC),
        )
        self._mount_mgr.write_ssh_config_entry(host)
        self._mount_mgr.ensure_rule_skeleton(host)
        if host.rtk_policy == RtkPolicy.MANAGED and host.arch != HostArch.UNSUPPORTED:
            receipt = await self._rtk_manager.probe_and_ensure_latest_rtk(
                host=host,
                private_key_path=target.private_key_path,
                env=env,
                force_install=False,
            )
            if receipt.current_version is not None:
                host = await self._host_repo.update_host_capabilities(
                    alias=host.alias,
                    privilege_mode=host.privilege_mode,
                    arch=host.arch,
                    rtk_version=receipt.current_version,
                    rtk_checked_at=datetime.now(tz=UTC),
                )
        return host

    async def process_batch_hosts_input(
        self, lex: UiLexicon, identity_slug: str, raw_text: str
    ) -> tuple[str, list[list[Button]]]:
        """Probes targets concurrently, upserts reachable hosts, installs RTK, and builds a receipt."""
        identity = await self._identity_repo.get_by_slug(identity_slug)
        if identity is None:
            return (
                format_wide_header_block(lex.cp_batch_receipt_title)
                + "\n\n"
                + lex.cp_batch_no_identities
                + f"\n{RICH_SPACER_MENU}",
                [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")]],
            )
        targets = self.parse_batch_host_lines(
            raw_text, identity.username, identity.private_key_path
        )
        if not targets:
            return (
                format_wide_header_block(lex.cp_batch_receipt_title)
                + "\n\n"
                + lex.cp_batch_invalid_input
                + f"\n{RICH_SPACER_MENU}",
                [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")]],
            )
        env = dict(os.environ)
        results = await probe_hosts_batch(targets, env, _RTK_BATCH_CONCURRENCY)
        lines: list[str] = [format_wide_header_block(lex.cp_batch_receipt_title), ""]
        any_saved = False
        for target, res in zip(targets, results, strict=True):
            target_label = f"{target.ssh_user}@{target.hostname_or_ip}:{target.ssh_port}"
            if res.auth_ok:
                saved_host = await self._persist_probed_host(
                    target, res, identity.id, env
                )
                any_saved = True
                rtk_str = (
                    lex.cp_host_rtk_installed.format(version=saved_host.rtk_version)
                    if saved_host.rtk_version is not None
                    else lex.cp_host_rtk_missing
                )
                lines.append(
                    lex.cp_batch_row_ok.format(
                        alias=saved_host.alias,
                        target=target_label,
                        priv=saved_host.privilege_mode.value,
                        arch=saved_host.arch.value,
                        rtk=rtk_str,
                    )
                )
            elif res.reachable:
                lines.append(
                    lex.cp_batch_row_auth_fail.format(
                        alias=target.alias,
                        target=target_label,
                        port=target.ssh_port,
                        user=target.ssh_user,
                        host=target.hostname_or_ip,
                    )
                )
            else:
                lines.append(
                    lex.cp_batch_row_unreachable.format(
                        alias=target.alias,
                        target=target_label,
                        detail=res.detail,
                    )
                )
        if any_saved:
            all_hosts = await self._host_repo.list_hosts()
            self._bootstrapper.sync_global_agents_md_host_map(all_hosts)
        lines.append(RICH_SPACER_MENU)
        return (
            "\n".join(lines),
            [[Button.inline(lex.btn_cp_host_back_hosts, b"cp:remount_hosts")]],
        )
