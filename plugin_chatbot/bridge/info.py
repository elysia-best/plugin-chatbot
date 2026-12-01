from __future__ import annotations

import asyncio
from typing import Any

from nonebot_plugin_uninfo import SceneType, get_interface

INFO_LOOKUP_TIMEOUT_SECONDS = 3.0


def _name(value: Any) -> str:
    for candidate in (getattr(value, "name", None), getattr(value, "nick", None)):
        if isinstance(candidate, str) and candidate.strip():
            return candidate.strip()
    return ""


async def resolve_group_name(bot: Any, group_id: str, current: str = "") -> str:
    if current:
        return current
    interface = get_interface(bot)
    if interface is not None:
        try:
            scene = await asyncio.wait_for(
                interface.get_scene(SceneType.GROUP, group_id),
                INFO_LOOKUP_TIMEOUT_SECONDS,
            )
            name = _name(scene)
            if name:
                return name
        except Exception:  # noqa: BLE001 - metadata lookup must not block messages
            pass
    return group_id


async def resolve_user_name(bot: Any, user_id: str, current: str = "") -> str:
    if current:
        return current
    interface = get_interface(bot)
    if interface is not None:
        try:
            user = await asyncio.wait_for(
                interface.get_user(user_id), INFO_LOOKUP_TIMEOUT_SECONDS
            )
            name = _name(user)
            if name:
                return name
        except Exception:  # noqa: BLE001 - metadata lookup must not block messages
            pass
    return user_id
