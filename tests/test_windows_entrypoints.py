"""Kiểm thử API nhúng của CLI, MCP và hook: lỗi phải giữ tiến trình còn hoạt động."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
from pathlib import Path
from unittest.mock import patch

from tests.support import IsolatedToolkitTest, temporary_environment
from tools import git_diff, memory_hook, tk, toolkit_mcp
from tools.check import run_unified_check
from tools.diff_impact import compact_code_search


class EntrypointTests(IsolatedToolkitTest):
    """Xác minh trả mã lỗi, JSON UTF-8 và trạng thái bộ nhớ qua nhiều lần gọi."""

    def run_cli(self, args: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = tk.main(args)
        return status, out.getvalue(), err.getvalue()

    def test_embedded_code_commands_keep_result_schema(self) -> None:
        (self.root / "app.py").write_text('def run() -> int:\n    """Chạy."""\n    return 1\n', encoding="utf-8")
        self.init_git(commit=True)
        cases = [("map", [], "map_text"), ("ws", [], "radar_text"),
                 ("outline", ["--file", "app.py"], "outline"),
                 ("sym", ["--file", "app.py", "--name", "run"], "code"),
                 ("diff", [], "files"), ("search", ["--query", "run"], "hits"),
                 ("check", ["--strict", "--changed"], "error_count")]
        for command, extra, key in cases:
            with self.subTest(command=command):
                status, output, error = self.run_cli([command, "--root", str(self.root), "--json", *extra])
                self.assertEqual(status, 0, error or output)
                self.assertIn(key, json.loads(output))

    def test_embedded_error_streams_and_json(self) -> None:
        (self.root / "broken.py").write_text("def broken(:", encoding="utf-8")
        status, output, error = self.run_cli(["sym", "--root", str(self.root), "--file", "broken.py", "--name", "broken"])
        self.assertEqual(status, 1)
        self.assertEqual(output, "")
        self.assertIn("Lỗi:", error)
        status, output, error = self.run_cli(["map", "--root", str(self.base / "missing"), "--json"])
        self.assertEqual(status, 1)
        self.assertFalse(json.loads(output)["ok"])
        self.assertEqual(error, "")

    def test_memory_cli_roundtrip_and_utf8(self) -> None:
        status, output, _ = self.run_cli(["mem", "save", "--project", str(self.root), "--title", "Quy ước", "--body", "Tiếng Việt", "--pin"])
        self.assertEqual(status, 0)
        item_id = str(json.loads(output)["id"])
        calls = [["search", "--project", str(self.root), "--query", "tieng viet"],
                 ["recent", "--project", str(self.root)], ["projects"], ["brief", "--project", str(self.root)],
                 ["curate", "--project", str(self.root)], ["pin", "--id", item_id, "--unpin"],
                 ["supersede", "--id", item_id], ["delete", "--id", item_id]]
        for command in calls:
            with self.subTest(command=command[0]):
                status, output, error = self.run_cli(["mem", *command])
                self.assertEqual(status, 0, error)
        self.assertEqual(json.loads(output), {"deleted": True, "id": int(item_id)})

    def test_legacy_ui_flags_and_init_preview(self) -> None:
        status, output, error = self.run_cli(["ui", "--root", str(self.root), "--json"])
        self.assertEqual(status, 0, error)
        self.assertEqual(json.loads(output)["scanned_files"], 0)
        target = self.base / "preview"
        status, output, error = self.run_cli(["init", "--template", "python-cli", "--target", str(target)])
        self.assertEqual(status, 0, error)
        self.assertEqual(json.loads(output)["mode"], "dry-run")
        self.assertFalse(target.exists())

    def test_mcp_stream_handles_invalid_arguments_then_ping(self) -> None:
        messages = ["", "{", "[]", '{"jsonrpc":"2.0","method":"notifications/initialized"}',
                    '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"memory_search","arguments":[]}}',
                    '{"jsonrpc":"2.0","id":2,"method":"ping"}']
        out = io.StringIO()
        with patch.object(toolkit_mcp.sys, "stdin", io.StringIO("\n".join(messages))), contextlib.redirect_stdout(out):
            self.assertEqual(toolkit_mcp.main(), 0)
        responses = [json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(len(responses), 4)
        self.assertTrue(responses[2]["result"]["isError"])
        self.assertEqual(responses[-1]["result"], {})

    def test_hook_malformed_input_or_corrupt_database_is_nonfatal(self) -> None:
        self.db_path.parent.mkdir()
        self.db_path.write_bytes(b"invalid fixture")
        for message in ("not-json", "[]", json.dumps({"cwd": str(self.root)})):
            with self.subTest(message=message):
                out = io.StringIO()
                with patch.object(memory_hook.sys, "stdin", io.StringIO(message)), contextlib.redirect_stdout(out):
                    self.assertEqual(memory_hook.main(), 0)
                self.assertEqual(json.loads(out.getvalue()), {})

    def test_environment_context_preserves_unrelated_empty_values(self) -> None:
        with temporary_environment(TOOLKIT_TEST_EMPTY=""):
            with temporary_environment(TOOLKIT_TEST_VALUE="fixture"):
                self.assertEqual(os.environ["TOOLKIT_TEST_EMPTY"], "")
            self.assertEqual(os.environ["TOOLKIT_TEST_EMPTY"], "")

    def test_search_reads_matching_source_once(self) -> None:
        source = self.root / "app.py"
        source.write_text("def run() -> int:\n    return 1\n", encoding="utf-8")
        original = Path.read_text
        reads: list[Path] = []

        def read(path: Path, *args: object, **kwargs: object) -> str:
            reads.append(path)
            return original(path, *args, **kwargs)

        with patch.object(Path, "read_text", read):
            self.assertEqual(compact_code_search(self.root, "return")["hits"][0]["symbol"], "run")
        self.assertEqual(reads.count(source), 1)

    def test_check_with_missing_git_and_data_files_is_nonfatal(self) -> None:
        (self.root / ".git").mkdir()
        (self.root / ".env").touch()
        (self.root / "data.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        with patch("subprocess.run", side_effect=FileNotFoundError("git")):
            self.assertTrue(run_unified_check(self.root)["ok"])
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("git", 5)):
            self.assertTrue(run_unified_check(self.root)["ok"])

    def test_git_quoted_headers_binary_stats_and_windows_batches(self) -> None:
        raw = 'diff --git a/a.py b/a.py\n+++ "b/a\\tb.py"\n@@ -1 +2 @@\n+return 1\n'
        hunks, secrets = git_diff._parse_patch(raw)
        self.assertEqual(hunks, {"a\tb.py": [(2, 2)]})
        self.assertEqual(secrets, [])
        self.assertEqual(git_diff._numstat("-\t-\timage.png\0"), {"image.png": (0, 0)})
        paths = [f"folder/{i}" + "x" * 180 for i in range(100)]
        batches = git_diff._batches(paths)
        self.assertGreater(len(batches), 1)
        self.assertEqual([item.removeprefix(":(literal)") for batch in batches for item in batch], paths)
        with patch.object(git_diff, "_run_git", return_value=None), self.assertRaises(ValueError):
            git_diff._text(self.root, ["diff"])

    def test_ui_missing_root_and_private_css(self) -> None:
        (self.root / ".env.css").touch()
        status, output, error = self.run_cli(["ui", "--root", str(self.root), "--json"])
        self.assertEqual(status, 0, error)
        self.assertEqual(json.loads(output)["scanned_files"], 0)
        status, output, error = self.run_cli(["ui", "--root", str(self.root / "missing"), "--json"])
        self.assertEqual(status, 1)
        self.assertFalse(json.loads(output)["ok"])

    def test_clean_malformed_manifest_has_controlled_result(self) -> None:
        (self.root / "package.json").write_text("[]", encoding="utf-8")
        (self.root / "pyproject.toml").write_text('project = "invalid fixture"', encoding="utf-8")
        status, output, error = self.run_cli(["clean", "--root", str(self.root), "--json"])
        self.assertEqual(status, 0, error)
        self.assertTrue(json.loads(output)["ok"])

    def test_ui_preset_does_not_resolve_link_before_rejecting(self) -> None:
        destination = self.root / "theme.css"
        destination.write_text("/* fixture */", encoding="utf-8")
        with patch.object(Path, "is_symlink", lambda path: path == destination):
            status, output, error = self.run_cli(["ui", "install", "--preset", "linear-dark", "--dest", str(destination), "--apply", "--json"])
        self.assertEqual(status, 1, error)
        self.assertFalse(json.loads(output)["ok"])
        self.assertEqual(destination.read_text(encoding="utf-8"), "/* fixture */")
