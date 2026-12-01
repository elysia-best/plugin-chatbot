from __future__ import annotations

import unittest
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import patch

from plugin_chatbot.bridge.command_interop import matches_alconna_command


class AlconnaCommandInteropTests(unittest.TestCase):
    @patch("plugin_chatbot.bridge.command_interop.command_manager.test")
    @patch("plugin_chatbot.bridge.command_interop.UniMessage.of")
    def test_matched_command_is_left_to_its_matcher(self, of, test) -> None:
        unified = object()
        of.return_value = unified
        test.return_value = SimpleNamespace(matched=True)

        self.assertTrue(
            matches_alconna_command("/other command", cast("Any", SimpleNamespace()))
        )
        of.assert_called_once()
        test.assert_called_once_with(unified)

    @patch("plugin_chatbot.bridge.command_interop.command_manager.test")
    @patch("plugin_chatbot.bridge.command_interop.UniMessage.of")
    def test_unmatched_message_continues_to_bridge(self, of, test) -> None:
        of.return_value = object()
        test.return_value = None
        self.assertFalse(
            matches_alconna_command("ordinary chat", cast("Any", SimpleNamespace()))
        )

    @patch("plugin_chatbot.bridge.command_interop.command_manager.test")
    @patch("plugin_chatbot.bridge.command_interop.UniMessage.of")
    def test_detection_error_does_not_break_message_handling(self, of, test) -> None:
        of.return_value = object()
        test.side_effect = RuntimeError("parser failed")
        self.assertFalse(
            matches_alconna_command("ordinary chat", cast("Any", SimpleNamespace()))
        )


if __name__ == "__main__":
    unittest.main()
