"""Append-only immutable trace page streamer for live and finalized agent turns."""

import asyncio
import contextlib

from telethon import TelegramClient
from telethon.errors import MessageNotModifiedError
from telethon.tl.custom import Message
from telethon.tl.types import TypeMessageEntity

from antigravity_core.lexicon import UiLexicon
from antigravity_core.presentation.keyboards import build_live_progress_keyboard
from antigravity_core.presentation.tg_renderer import (
    edit_rich_html_or_standard_message,
    send_rich_html_or_standard_message,
    supports_native_rich_html,
)


class TraceStreamState:
    """Tracks sent trace messages and sealed immutable page indices for a single turn."""

    __slots__ = ("rendered_page_state", "sealed_page_indices", "trace_msgs")

    def __init__(self, initial_status_msg: Message) -> None:
        self.trace_msgs: list[Message] = [initial_status_msg]
        self.rendered_page_state: dict[int, tuple[str, bool]] = {}
        self.sealed_page_indices: set[int] = set()


class TraceStreamRenderer:
    """Renders live and final execution traces using append-only sealed pages."""

    def __init__(self, client: TelegramClient, forum_chat_id: int) -> None:
        self._client = client
        self._forum_chat_id = forum_chat_id

    async def sync_pages(
        self,
        topic_id: int,
        state: TraceStreamState,
        lex: UiLexicon,
        pages: list[tuple[str, list[TypeMessageEntity]]],
        rich_html_pages: list[str],
        is_final: bool,
    ) -> None:
        """Synchronizes only unsealed pages; completed earlier pages are never re-edited."""
        if supports_native_rich_html() and rich_html_pages and pages:
            await self._sync_rich_html_pages(
                topic_id=topic_id,
                state=state,
                lex=lex,
                pages=pages,
                rich_html_pages=rich_html_pages,
                is_final=is_final,
            )
            return

        await self._sync_plain_pages(
            topic_id=topic_id,
            state=state,
            lex=lex,
            pages=pages,
            is_final=is_final,
        )

    async def finalize_pages(
        self,
        topic_id: int,
        state: TraceStreamState,
        lex: UiLexicon,
        sync_lock: asyncio.Lock,
        final_pages: list[tuple[str, list[TypeMessageEntity]]],
        final_rich_html_pages: list[str],
    ) -> None:
        """Finalizes only the active unsealed page(s) and seals the entire turn."""
        if final_pages:
            async with sync_lock:
                await self.sync_pages(
                    topic_id=topic_id,
                    state=state,
                    lex=lex,
                    pages=final_pages,
                    rich_html_pages=final_rich_html_pages,
                    is_final=True,
                )
            for idx in range(len(state.trace_msgs)):
                state.sealed_page_indices.add(idx)
            return

        if len(state.trace_msgs) == 1:
            placeholder_id = state.trace_msgs[0].id
            await self._client.delete_messages(
                entity=self._forum_chat_id,
                message_ids=[placeholder_id],
            )
            state.trace_msgs.clear()

    async def _sync_rich_html_pages(
        self,
        topic_id: int,
        state: TraceStreamState,
        lex: UiLexicon,
        pages: list[tuple[str, list[TypeMessageEntity]]],
        rich_html_pages: list[str],
        is_final: bool,
    ) -> None:
        total_html = len(rich_html_pages)
        for idx, html_page in enumerate(rich_html_pages):
            if idx in state.sealed_page_indices:
                continue
            fb_text, fb_ents = pages[min(idx, len(pages) - 1)]
            is_last_page = idx == total_html - 1
            has_cancel_btn = (not is_final) and is_last_page
            kb = (
                build_live_progress_keyboard(lex, topic_id)
                if has_cancel_btn
                else None
            )
            desired_html = (html_page, has_cancel_btn)

            if idx < len(state.trace_msgs):
                if (
                    idx not in state.rendered_page_state
                    or state.rendered_page_state[idx] != desired_html
                ):
                    with contextlib.suppress(MessageNotModifiedError):
                        await edit_rich_html_or_standard_message(
                            client=self._client,
                            chat_id=self._forum_chat_id,
                            message_id=state.trace_msgs[idx].id,
                            html_text=html_page,
                            fallback_text=fb_text,
                            fallback_entities=fb_ents,
                            buttons=kb,
                        )
                    state.rendered_page_state[idx] = desired_html
            else:
                sent_html = await send_rich_html_or_standard_message(
                    client=self._client,
                    chat_id=self._forum_chat_id,
                    html_text=html_page,
                    fallback_text=fb_text,
                    fallback_entities=fb_ents,
                    reply_to=topic_id,
                    top_msg_id=topic_id,
                    silent=True,
                    buttons=kb,
                )
                state.trace_msgs.append(sent_html)
                state.rendered_page_state[idx] = desired_html

            if (not is_last_page) and (not has_cancel_btn):
                state.sealed_page_indices.add(idx)

    async def _sync_plain_pages(
        self,
        topic_id: int,
        state: TraceStreamState,
        lex: UiLexicon,
        pages: list[tuple[str, list[TypeMessageEntity]]],
        is_final: bool,
    ) -> None:
        total_pages = len(pages)
        for idx, (page_text, ents) in enumerate(pages):
            if idx in state.sealed_page_indices:
                continue
            is_last_page = idx == total_pages - 1
            has_cancel_btn = (not is_final) and is_last_page
            desired_state = (page_text, has_cancel_btn)
            kb = (
                build_live_progress_keyboard(lex, topic_id)
                if has_cancel_btn
                else None
            )

            if idx < len(state.trace_msgs):
                if (
                    idx not in state.rendered_page_state
                    or state.rendered_page_state[idx] != desired_state
                ):
                    with contextlib.suppress(MessageNotModifiedError):
                        await self._client.edit_message(
                            entity=self._forum_chat_id,
                            message=state.trace_msgs[idx].id,
                            text=page_text,
                            formatting_entities=ents,
                            buttons=kb,
                        )
                    state.rendered_page_state[idx] = desired_state
            else:
                new_msg: Message = await self._client.send_message(
                    entity=self._forum_chat_id,
                    message=page_text,
                    formatting_entities=ents,
                    reply_to=topic_id,
                    silent=True,
                    buttons=kb,
                )
                state.trace_msgs.append(new_msg)
                state.rendered_page_state[idx] = desired_state

            if (not is_last_page) and (not has_cancel_btn):
                state.sealed_page_indices.add(idx)
