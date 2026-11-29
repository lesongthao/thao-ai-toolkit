"""Kiểm chứng doctor và chuẩn hóa lệnh mà không đọc cấu hình người dùng thật."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

from tests.support import IsolatedToolkitTest
from tools import cli_utils, doctor


class WindowsDoctorTests(IsolatedToolkitTest):
    """Mọi hook và executable giả lập đều được giới hạn trong fixture."""

    def test_doctor_with_missing_tools_and_local_hooks(self) -> None:
        hooks = self.root / ".codex" / "hooks.json"
        hooks.parent.mkdir()
        hooks.write_text(json.dumps({"SessionStart": [{"hooks": []}]}), encoding="utf-8")
        with patch.object(Path, "home", return_value=self.base), patch.object(doctor, "locate", return_value=None), patch.object(doctor, "antigravity_fallback", return_value=None):
            result = doctor.doctor(self.root)
        self.assertFalse(result["ok"])
        self.assertTrue(result["memory_db"]["ok"])
        self.assertEqual(len(result["warnings"]), 1)
        self.assertTrue(result["tools"][0]["version"].startswith("Python"))

    def test_version_handles_timeout_and_empty_output(self) -> None:
        self.assertFalse(doctor.version("missing", None)["found"])
        with patch.object(doctor, "resolve_argv", return_value=[sys.executable]):
            with patch.object(doctor.subprocess, "run", side_effect=subprocess.TimeoutExpired("fixture", 1)):
                self.assertEqual(doctor.version("fixture", sys.executable)["error"], "TimeoutExpired")
            with patch.object(doctor.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "", "")):
                self.assertEqual(doctor.version("fixture", sys.executable)["exit_code"], 0)

    def test_resolve_argv_preserves_shell_metacharacters(self) -> None:
        args = [sys.executable, "--version", "& literal", "$(literal)", "tiếng Việt"]
        self.assertEqual(cli_utils.resolve_argv(args)[1:], args[1:])
        for invalid in ([], ["invalid\0name"]):
            with self.assertRaises(ValueError):
                cli_utils.resolve_argv(invalid)
        wrapper = self.root / "unsafe.cmd"
        wrapper.touch()
        with self.assertRaises(ValueError):
            cli_utils.resolve_argv([str(wrapper)])

    def test_resolve_node_wrapper_without_shell(self) -> None:
        wrapper = self.root / "npm.cmd"
        wrapper.touch()
        node = self.root / "node.exe"
        node.touch()
        script = self.root / "node_modules" / "npm" / "bin" / "npm-cli.js"
        script.parent.mkdir(parents=True)
        script.touch()
        self.assertEqual(cli_utils.resolve_argv([str(wrapper), "a&b"]), [str(node), str(script), "a&b"])

    def test_hooks_invalid_structures_return_issues(self) -> None:
        target = self.root / "hooks.json"
        for raw in ("{", "[]", '{"SessionStart":1}', '{"SessionStart":[1]}', '{"Stop":[{"hooks":[1]}]}'):
            with self.subTest(raw=raw):
                target.write_text(raw, encoding="utf-8")
                self.assertTrue(doctor.validate_hooks_file(target))
