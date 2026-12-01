"""Helpers for cooperating with other Alconna command matchers."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from nonebot_plugin_alconna import UniMessage, command_manager

if TYPE_CHECKING:
    from nonebot.adapters import Bot


def matches_alconna_command(message: Any, bot: Bot) -> bool:
    """Return whether another registered Alconna command accepts a message."""
    try:
        unified = UniMessage.of(message, bot=bot)
        return bool(unified and command_manager.test(unified))
    except Exception:  # noqa: BLE001 - command detection must not break message handling
        return False
