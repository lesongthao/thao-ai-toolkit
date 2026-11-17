"""Các điều kiện không được nhận nhầm là một lượt AI thành công."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from tools.agent_exchange import parse_antigravity, prepare_prompt, safe_file, stop_tree


def envelope(**updates: object) -> str:
    result = {"status": "SUCCESS", "response": "Kết quả review", **updates}
    return json.dumps({"event": "result", "result": result})


class ExchangeTests(unittest.TestCase):
    def test_success_preserves_response(self) -> None:
        result = parse_antigravity(envelope(), "", 0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["response"], "Kết quả review")

    def test_exit_zero_is_not_enough(self) -> None:
        for output in ["", "{}", envelope(status="ERROR"), envelope(response="")]:
            with self.subTest(output=output):
                self.assertFalse(parse_antigravity(output, "", 0)["ok"])

    def test_partial_timeout_and_permission_denial_fail(self) -> None:
        self.assertFalse(parse_antigravity(envelope(finished_reason="print_timeout"), "", 0)["ok"])
        self.assertFalse(parse_antigravity(envelope(), "command was auto-denied", 0)["ok"])
        self.assertFalse(parse_antigravity(envelope(), "", 1)["ok"])
        self.assertFalse(parse_antigravity(envelope(), "Terminal sandbox unavailable", 0)["ok"])

    def test_multiple_turns_are_not_silently_accepted(self) -> None:
        self.assertFalse(parse_antigravity(envelope() + "\n" + envelope(), "", 0)["ok"])

    def test_structured_stdout_tool_denial_is_not_success(self) -> None:
        denied = json.dumps({"event": "tool_result", "error": "command was auto-denied"})
        self.assertFalse(parse_antigravity(denied + "\n" + envelope(), "", 0)["ok"])

    def test_taskkill_failure_still_attempts_to_stop_cli(self) -> None:
        for error in [OSError("missing taskkill"), subprocess.TimeoutExpired("taskkill", 15)]:
            proc = Mock(pid=12345)
            proc.poll.return_value = None
            with patch("tools.agent_exchange.os.name", "nt"), \
                    patch("tools.agent_exchange.subprocess.run", side_effect=error):
                stop_tree(proc)
            proc.kill.assert_called_once()
            proc.wait.assert_called_once()

    def test_context_cannot_escape_or_include_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("fake value", encoding="utf-8")
            with self.assertRaises(ValueError):
                safe_file(root, "../outside.md")
            with self.assertRaises(ValueError):
                safe_file(root, ".env")

    def test_windows_case_variants_of_private_paths_are_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in [".ENV", "AUTH.JSON", ".CODEX/settings.txt", ".GeMiNi/config.txt"]:
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("fake private content", encoding="utf-8")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    prepare_prompt(root, name, [], "review")

    def test_known_secret_is_rejected_before_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "task.md").write_text("sk-proj-" + "a" * 30, encoding="utf-8")
            with self.assertRaises(ValueError):
                prepare_prompt(root, "task.md", [], "review")

    def test_no_silent_context_truncation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "task.md").write_text("x" * 33_000, encoding="utf-8")
            with self.assertRaises(ValueError):
                prepare_prompt(root, "task.md", [], "review")

    def test_private_key_header_rejected_but_regex_example_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "task.md"
            path.write_text("-----BEGIN PRIVATE KEY-----", encoding="utf-8")
            with self.assertRaises(ValueError):
                prepare_prompt(root, "task.md", [], "review")
            path.write_text(r"pattern = r'-----BEGIN (?:RSA |EC )?PRIVATE KEY-----'",
                            encoding="utf-8")
            self.assertIn("pattern", prepare_prompt(root, "task.md", [], "review"))


if __name__ == "__main__":
    unittest.main()
