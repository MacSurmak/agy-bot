"""Dedicated instant DB-backed host card and batch RTK UI controller (100% UiLexicon)."""

import asyncio
from collections.abc import Awaitable, Callable
import os
from typing import Final

from telethon import events
from telethon.tl.custom import Button

from antigravity_core.domain.enums import RtkPolicy
from antigravity_core.domain.models import RemoteHost
from antigravity_core.infrastructure.database.repositories import (
    RemoteHostRepository,
    SshCredentialRepository,
    SshIdentityRepository,
)
from antigravity_core.infrastructure.remotes.rtk_manager import RtkManager
from antigravity_core.infrastructure.remotes.sshfs_mount_mgr import RemoteMountManager
from antigravity_core.lexicon import UiLexicon
from antigravity_core.presentation.formatters import (
    RICH_SPACER_MENU,
    format_wide_header_block,
)

_RTK_BATCH_CONCURRENCY: Final[int] = 6


class HostsPanelUI:
    """Handles instant DB-backed host cards, policy toggles, and user-space RTK updates."""

    def __init__(
        self,
        host_repo: RemoteHostRepository,
        identity_repo: SshIdentityRepository,
        cred_repo: SshCredentialRepository,
        mount_mgr: RemoteMountManager,
        rtk_manager: RtkManager,
        safe_edit_cb: Callable[[events.CallbackQuery.Event, str, list[list[Button]] | None], Awaitable[None]],
    ) -> None:
        self._host_repo = host_repo
        self._identity_repo = identity_repo
        self._cred_repo = cred_repo
        self._mount_mgr = mount_mgr
        self._rtk_manager = rtk_manager
        self._safe_edit = safe_edit_cb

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
        rows: list[list[Button]] = [
            [
                Button.inline(
                    lex.btn_cp_host_probe_rtk,
                    f"cp:host_inst:{host.alias}:rtk".encode("utf-8"),
                )
            ],
            [
                Button.inline(
                    lex.btn_cp_host_sudo_toggle.format(sudo_badge=sudo_badge),
                    f"cp:host_sudo_toggle:{host.alias}".encode("utf-8"),
                ),
                Button.inline(
                    lex.btn_cp_host_rtk_toggle.format(rtk_policy=host.rtk_policy.value),
                    f"cp:host_rtk_toggle:{host.alias}".encode("utf-8"),
                ),
            ],
        ]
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
        """Dispatches all cp:host_* and cp:hosts_rtk_update_all callbacks."""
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
