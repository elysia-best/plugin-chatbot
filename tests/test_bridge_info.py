from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from nonebot_plugin_uninfo import Scene, SceneType

from plugin_chatbot.bridge.info import resolve_group_name, resolve_user_name


class GroupNameTests(unittest.IsolatedAsyncioTestCase):
    @patch("plugin_chatbot.bridge.info.get_interface", return_value=None)
    async def test_unsupported_adapter_uses_user_id_without_private_api(self, _get_interface) -> None:
        bot = SimpleNamespace(self_id="@bot:example.org")
        self.assertEqual(
            await resolve_user_name(bot, bot.self_id, bot.self_id), bot.self_id
        )

    @patch("plugin_chatbot.bridge.info.get_interface")
    async def test_uses_unified_scene_name(self, get_interface) -> None:
        interface = SimpleNamespace(
            get_scene=AsyncMock(
                return_value=Scene(id="g1", type=SceneType.GROUP, name="Group")
            )
        )
        get_interface.return_value = interface
        self.assertEqual(
            await resolve_group_name(SimpleNamespace(), "g1"), "Group"
        )
        interface.get_scene.assert_awaited_once_with(SceneType.GROUP, "g1")

    @patch("plugin_chatbot.bridge.info.get_interface")
    async def test_keeps_existing_group_name_without_query(self, get_interface) -> None:
        self.assertEqual(
            await resolve_group_name(SimpleNamespace(), "g1", "Event name"),
            "Event name",
        )
        get_interface.assert_not_called()

    @patch("plugin_chatbot.bridge.info.get_interface")
    async def test_missing_or_failed_scene_falls_back_to_id(self, get_interface) -> None:
        interface = SimpleNamespace(get_scene=AsyncMock(return_value=None))
        get_interface.return_value = interface
        self.assertEqual(await resolve_group_name(SimpleNamespace(), "g1"), "g1")
        interface.get_scene.side_effect = RuntimeError("api down")
        self.assertEqual(await resolve_group_name(SimpleNamespace(), "g1"), "g1")

    @patch("plugin_chatbot.bridge.info.get_interface")
    async def test_uses_unified_user_name_and_falls_back_to_id(self, get_interface) -> None:
        interface = SimpleNamespace(
            get_user=AsyncMock(return_value=SimpleNamespace(name="Bot name", nick=None))
        )
        get_interface.return_value = interface
        self.assertEqual(await resolve_user_name(SimpleNamespace(), "u1"), "Bot name")
        interface.get_user.return_value = None
        self.assertEqual(await resolve_user_name(SimpleNamespace(), "u1"), "u1")
        interface.get_user.side_effect = RuntimeError("api down")
        self.assertEqual(await resolve_user_name(SimpleNamespace(), "u1"), "u1")


if __name__ == "__main__":
    unittest.main()
