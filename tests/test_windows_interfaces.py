"""Kiểm thử giao diện CLI và MCP Stdio bằng tiến trình Windows thật."""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

from tests.support import IsolatedToolkitTest, ROOT
from tools.toolkit_mcp import dispatch_tool, handle_rpc, tool_definitions


class WindowsCliTests(IsolatedToolkitTest):
    """Bao phủ lệnh chính, mã thoát lỗi và các kho trống/không Git."""

    def test_main_commands_on_unicode_project(self) -> None:
        source = self.root / "mã nguồn.py"
        source.write_text('def chao() -> int:\n    """Chào."""\n    return 1\n', encoding="utf-8")
        self.init_git(commit=True)
        commands = [
            ["map", "--root", str(self.root), "--json"],
            ["ws", "--root", str(self.root), "--json"],
            ["outline", "--root", str(self.root), "--file", source.name, "--json"],
            ["sym", "--root", str(self.root), "--file", source.name, "--name", "chao", "--json"],
            ["diff", "--root", str(self.root), "--json"],
            ["search", "--root", str(self.root), "--query", "Chào", "--json"],
            ["ui", "audit", "--root", str(self.root), "--json"],
            ["clean", "--root", str(self.root), "--json"],
            ["check", "--root", str(self.root), "--strict", "--json"],
        ]
        for command in commands:
            with self.subTest(command=command[0]):
                proc = self.cli(*command)
                self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
                self.assertTrue(json.loads(proc.stdout)["ok"])
        handoff = self.cli("handoff", "--project", str(self.root), "--summary", "Đã kiểm thử", "--next", "Bàn giao")
        self.assertEqual(handoff.returncode, 0, handoff.stderr)
        self.assertIn("test-main@", json.loads(handoff.stdout)["body"])
        self.assertIn("Đã kiểm thử", self.cli("brief", "--project", str(self.root)).stdout)

    def test_empty_and_no_git_projects(self) -> None:
        for command in ("map", "ws", "clean", "check"):
            with self.subTest(command=command):
                proc = self.cli(command, "--root", str(self.root), "--json")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertTrue(json.loads(proc.stdout)["ok"])
        proc = self.cli("diff", "--root", str(self.root), "--json")
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(json.loads(proc.stdout)["ok"])
        self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(self.cli("check", "--root", str(self.root), "--changed").returncode, 0)

    def test_missing_root_is_error_for_every_scanner(self) -> None:
        for command in ("map", "ws", "clean", "check", "diff", "search"):
            args = [command, "--root", str(self.root / "missing"), "--json"]
            if command == "search":
                args.extend(["--query", "anything"])
            with self.subTest(command=command):
                proc = self.cli(*args)
                self.assertEqual(proc.returncode, 1, proc.stdout)
                self.assertFalse(json.loads(proc.stdout)["ok"])
                self.assertNotIn("Traceback", proc.stderr)

    def test_invalid_symbol_syntax_and_clean_apply_report_errors(self) -> None:
        (self.root / "broken.py").write_text("def broken(:", encoding="utf-8")
        commands = [
            ["sym", "--root", str(self.root), "--file", "broken.py", "--name", "broken", "--json"],
            ["outline", "--root", str(self.root), "--file", "missing.py", "--json"],
            ["clean", "--root", str(self.root), "--apply", "--json"],
            ["search", "--root", str(self.root), "--query", " ", "--json"],
        ]
        for command in commands:
            with self.subTest(command=command[0]):
                proc = self.cli(*command)
                self.assertEqual(proc.returncode, 1)
                self.assertFalse(json.loads(proc.stdout)["ok"])
                self.assertNotIn("Traceback", proc.stderr)


class WindowsMcpTests(IsolatedToolkitTest):
    """Kiểm chứng 5 tool công bố và phục hồi sau yêu cầu RPC lỗi."""

    def call(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        response = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}})
        self.assertFalse(response["result"]["isError"], response)
        return json.loads(response["result"]["content"][0]["text"])

    def test_all_tools_and_repo_modes(self) -> None:
        (self.root / "app.py").write_text('def run() -> int:\n    """Chạy."""\n    return 0\n', encoding="utf-8")
        self.init_git(commit=True)
        self.call("memory_save", {"project_dir": str(self.root), "kind": "decision", "title": "SQLite", "body": "Dữ liệu tạm"})
        self.call("memory_save", {"project_dir": str(self.root), "kind": "handoff", "body": "Xong", "next_steps": "Kiểm thử"})
        self.assertEqual(self.call("memory_search", {"query": "SQLite", "project_dir": str(self.root)})["count"], 1)
        self.assertIn("Xong", self.call("memory_search", {"project_dir": str(self.root), "mode": "brief"})["brief"])
        for mode in ("map", "workspace", "outline", "symbol", "diff", "search", "pack"):
            args = {"workspace_dir": str(self.root), "mode": mode, "rel_path": "app.py", "symbol_name": "HEAD" if mode == "diff" else "run", "focus": "run", "files": ["app.py"]}
            with self.subTest(mode=mode):
                self.assertTrue(self.call("repo_map", args)["ok"])
        self.call("project_check", {"workspace_dir": str(self.root), "strict": True})
        target = self.base / "new-project"
        self.call("project_init", {"target_dir": str(target), "template": "python-cli"})
        self.assertFalse(target.exists())
        self.call("project_init", {"target_dir": str(target), "template": "python-cli", "apply": True})
        self.assertTrue((target / "README.md").is_file())

    def test_invalid_arguments_cannot_turn_into_writes(self) -> None:
        cases = [
            ("project_init", {"template": "python-cli", "target_dir": str(self.base / "unsafe"), "apply": "false"}),
            ("repo_map", {"workspace_dir": str(self.root), "mode": "typo"}),
            ("repo_map", {"workspace_dir": str(self.root), "files": [1]}),
            ("repo_map", {}), ("memory_search", {"limit": True}), ("missing_tool", {}),
        ]
        for name, args in cases:
            with self.subTest(name=name, args=args), self.assertRaises(ValueError):
                dispatch_tool(name, args)
        self.assertFalse((self.base / "unsafe").exists())

    def test_list_returns_independent_schema(self) -> None:
        definitions = tool_definitions()
        definitions[0]["inputSchema"]["required"].clear()
        self.assertEqual(tool_definitions()[0]["inputSchema"]["required"], ["project_dir", "kind", "body"])

    def test_rpc_bad_envelopes_notifications_and_zero_id(self) -> None:
        for invalid in (None, [], 1, "x", {}, {"jsonrpc": "1.0", "method": "ping"}, {"jsonrpc": "2.0", "method": "ping", "id": {}}):
            with self.subTest(value=invalid):
                self.assertEqual(handle_rpc(invalid)["error"]["code"], -32600)
        self.assertIsNone(handle_rpc({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        self.assertEqual(handle_rpc({"jsonrpc": "2.0", "method": "ping", "id": 0})["result"], {})
        self.assertEqual(handle_rpc({"jsonrpc": "2.0", "method": "ping", "id": 1, "params": []})["error"]["code"], -32602)
        self.assertEqual(handle_rpc({"jsonrpc": "2.0", "method": "unknown", "id": 1})["error"]["code"], -32601)

    def test_stdio_recovers_after_malformed_json_and_syntax_error(self) -> None:
        (self.root / "broken.py").write_text("def broken(:", encoding="utf-8")
        request = {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "repo_map", "arguments": {"workspace_dir": str(self.root), "mode": "symbol", "rel_path": "broken.py", "symbol_name": "broken"}}}
        lines = ["{", "[]", json.dumps(request, ensure_ascii=False), '{"jsonrpc":"2.0","id":4,"method":"ping"}']
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "tools/toolkit_mcp.py")], input="\n".join(lines) + "\n", capture_output=True, text=True, encoding="utf-8", timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        responses = [json.loads(line) for line in proc.stdout.splitlines()]
        self.assertEqual(len(responses), 4)
        self.assertEqual(responses[0]["error"]["code"], -32700)
        self.assertEqual(responses[1]["error"]["code"], -32600)
        self.assertTrue(responses[2]["result"]["isError"])
        self.assertEqual(responses[3]["result"], {})
