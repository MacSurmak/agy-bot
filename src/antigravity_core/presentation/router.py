import asyncio
from typing import Final

from loguru import logger
from telethon import TelegramClient, events
from telethon.tl.custom import Message

from antigravity_core.application.batcher import MessageBatcher
from antigravity_core.config.static_config import StaticConfig
from antigravity_core.domain.enums import UserRole
from antigravity_core.infrastructure.database.repositories import (
    AccessControlRepository,
    SettingsRepository,
)
from antigravity_core.infrastructure.media.mtproto_media import MediaService
from antigravity_core.infrastructure.remotes.sshfs_mount_mgr import RemoteMountManager
from antigravity_core.lexicon import get_lexicon
from antigravity_core.presentation.control_panel_ui import ControlPanelUI
from antigravity_core.presentation.tg_renderer import extract_incoming_message_markdown
from antigravity_core.presentation.workspace_topic_ui import WorkspaceTopicUI

_WS_MIN_ACTION_PARTS: Final[int] = 2
_WS_MIN_TOPIC_PARTS: Final[int] = 3
_INSTANT_ACK_CP_EXACT: Final[frozenset[str]] = frozenset(
    {
        "cp:refresh",
        "cp:auth_menu",
        "cp:switch_default_acc",
        "cp:remount_hosts",
        "cp:tasks_menu",
        "cp:settings_menu",
        "cp:access_menu",
        "cp:show_ssh_key",
        "cp:new_topic",
    }
)
_INSTANT_ACK_CP_PREFIXES: Final[tuple[str, ...]] = (
    "cp:auth_page:",
    "cp:acc_view:",
    "cp:hosts_page:",
    "cp:edit_set:",
    "cp:def_mgrp:",
    "cp:host_view:",
    "cp:host_tools:",
    "cp:host_sudo_toggle:",
    "cp:host_rtk_toggle:",
)
_INSTANT_ACK_WS_ACTIONS: Final[frozenset[str]] = frozenset(
    {
        "close_sub",
        "back_card",
        "flush_files",
        "confirm_dir",
        "custom_dir",
        "sudo_ok",
        "sudo_cb",
        "sudo_no",
        "ssh_keyonly",
        "ssh_keyready",
        "history",
        "models",
        "mgrp",
        "accounts",
        "dirs",
    }
)


def _should_instant_ack_cp(data_str: str) -> bool:
    return data_str in _INSTANT_ACK_CP_EXACT or data_str.startswith(
        _INSTANT_ACK_CP_PREFIXES
    )


def _should_instant_ack_ws(data_str: str) -> bool:
    parts = data_str.split(":", _WS_MIN_TOPIC_PARTS)
    return len(parts) >= _WS_MIN_ACTION_PARTS and parts[1] in _INSTANT_ACK_WS_ACTIONS


def extract_topic_id(message: Message) -> int:
    """Section 5.1 Master Spec: Canonical MTProto Forum Topic ID extractor."""
    reply_to = getattr(message, "reply_to", None)
    if reply_to is not None and getattr(reply_to, "forum_topic", False):
        top_id = getattr(reply_to, "reply_to_top_id", None)
        if top_id is not None:
            return int(top_id)
        msg_id = getattr(reply_to, "reply_to_msg_id", None)
        if msg_id is not None:
            return int(msg_id)
    return 1


class TelegramEventRouter:
    """Routes incoming Telethon events between #Control-Panel and parallel Workspace Topics."""

    def __init__(
        self,
        client: TelegramClient,
        static_config: StaticConfig,
        settings_repo: SettingsRepository,
        access_repo: AccessControlRepository,
        media_service: MediaService,
        mount_mgr: RemoteMountManager,
        batcher: MessageBatcher,
        control_panel_ui: ControlPanelUI,
        workspace_ui: WorkspaceTopicUI,
    ) -> None:
        self._client = client
        self._cfg = static_config
        self._settings_repo = settings_repo
        self._access_repo = access_repo
        self._media = media_service
        self._mount_mgr = mount_mgr
        self._batcher = batcher
        self._cp_ui = control_panel_ui
        self._ws_ui = workspace_ui
        self._ack_tasks: set[asyncio.Task[None]] = set()

    def _on_ack_task_done(self, task: asyncio.Task[None]) -> None:
        self._ack_tasks.discard(task)
        if not task.cancelled():
            exc = task.exception()
            if exc is not None:
                logger.opt(exception=exc).warning("Instant callback ACK task failed")

    def _fire_instant_ack(self, event: events.CallbackQuery.Event) -> None:
        async def _ack() -> None:
            await event.answer()

        task = asyncio.create_task(_ack())
        self._ack_tasks.add(task)
        task.add_done_callback(self._on_ack_task_done)

    def register_handlers(self) -> None:
        self._client.add_event_handler(
            self._on_new_message,
            events.NewMessage(chats=[self._cfg.telegram.forum_chat_id], incoming=True),
        )
        self._client.add_event_handler(
            self._on_callback_query,
            events.CallbackQuery(chats=[self._cfg.telegram.forum_chat_id]),
        )

    async def _check_authorized(self, user_id: int, topic_id: int) -> bool:
        if user_id == self._cfg.telegram.owner_telegram_id:
            return True
        user = await self._access_repo.get_user(user_id)
        if user is None or not user.is_active:
            return False
        if user.role == UserRole.OWNER:
            return True
        if topic_id == self._cfg.telegram.control_panel_topic_id:
            return False
        return not user.allowed_topic_ids or topic_id in user.allowed_topic_ids

    async def _on_new_message(self, event: events.NewMessage.Event) -> None:
        message: Message = event.message
        if message.out or message.action is not None:
            return

        sender_id = int(event.sender_id) if event.sender_id is not None else 0
        topic_id = extract_topic_id(message)
        raw_text = extract_incoming_message_markdown(message)
        logger.info(
            "Incoming Telegram message: topic_id={} msg_id={} sender_id={} text_chars={} has_media={}",
            topic_id,
            message.id,
            sender_id,
            len(raw_text),
            message.media is not None,
        )

        if raw_text.startswith("/redeem "):
            settings = await self._settings_repo.load_settings()
            lex = get_lexicon(settings.ui_language)
            token = raw_text.split(maxsplit=1)[1].strip()
            try:
                sender = await event.get_sender()
                uname = getattr(sender, "username", None) or str(sender_id)
                await self._access_repo.redeem_invite(token, sender_id, uname)
                await event.reply(lex.router_invite_redeemed)
            except Exception as exc:
                await event.reply(lex.router_invite_failed.format(error=exc))
            return

        if not await self._check_authorized(sender_id, topic_id):
            return

        if topic_id == self._cfg.telegram.control_panel_topic_id:
            await self._cp_ui.handle_text_input(event)
            return

        if self._mount_mgr.has_pending_password_prompt(topic_id) and raw_text:
            await message.delete()
            self._mount_mgr.submit_password_from_telegram(topic_id, raw_text)
            await self._ws_ui.acknowledge_password_received(topic_id)
            return

        if raw_text.startswith("/") and message.media is None:
            handled = await self._ws_ui.handle_slash_command(topic_id, raw_text)
            if handled:
                return

        downloaded_files: list[str] = []
        if message.media is not None and message.file is not None:
            saved_path = await self._media.download_message_media(message, topic_id)
            downloaded_files.append(str(saved_path))

        is_multi = (
            message.fwd_from is not None
            or message.grouped_id is not None
            or len(downloaded_files) > 0
        )
        await self._batcher.enqueue(
            topic_id=topic_id,
            message_id=message.id,
            sender_id=sender_id,
            text_segment=raw_text,
            downloaded_files=downloaded_files,
            is_multi_part_or_forward=is_multi,
        )

    async def _on_callback_query(self, event: events.CallbackQuery.Event) -> None:
        sender_id = int(event.sender_id or 0)
        data_str = event.data.decode("utf-8", errors="replace")

        if data_str.startswith("cp:"):
            if sender_id != self._cfg.telegram.owner_telegram_id:
                settings = await self._settings_repo.load_settings()
                lex = get_lexicon(settings.ui_language)
                await event.answer(lex.router_toast_owner_only, alert=True)
                return
            if _should_instant_ack_cp(data_str):
                self._fire_instant_ack(event)
            await self._cp_ui.handle_callback(event, data_str)
            return

        if data_str.startswith("ws:"):
            parts = data_str.split(":")
            topic_id = (
                int(parts[2])
                if len(parts) >= _WS_MIN_TOPIC_PARTS and parts[2].isdigit()
                else 1
            )
            if not await self._check_authorized(sender_id, topic_id):
                settings = await self._settings_repo.load_settings()
                lex = get_lexicon(settings.ui_language)
                await event.answer(lex.router_toast_access_denied, alert=True)
                return
            if _should_instant_ack_ws(data_str):
                self._fire_instant_ack(event)
            await self._ws_ui.handle_callback(event, data_str)
