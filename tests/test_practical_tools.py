"""Kiểm thử toàn diện cho bộ đồ nghề thực chiến 1.0.0: memory_store, repo_map, check, init_project, memory_hook, toolkit_mcp."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.check import run_unified_check
from tools.init_project import init_project
from tools.memory_hook import build_session_start_response
from tools.memory_store import delete_memory, format_session_brief, list_projects, save_memory, search_memories
from tools.repo_map import build_repo_map, extract_symbol, pack_files
from tools.toolkit_mcp import handle_rpc
from tests.support import temporary_environment


class PracticalToolsTest(unittest.TestCase):
    """Kiểm chứng hoạt động thực tế trên tệp và SQLite thật (cô lập bằng thư mục tạm)."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="thao-tools-100-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.proj = self.root / "sample_app"
        self.proj.mkdir()
        self.db_path = self.root / "home" / "memory.db"
        self.enterContext(temporary_environment(THAO_TOOLKIT_HOME=str(self.db_path.parent)))

    def test_memory_store_fts5_upsert_secret_guard_and_brief(self) -> None:
        first = save_memory(
            self.proj, "decision", "Dùng SQLite WAL",
            "Chọn SQLite chế độ WAL thay Postgres cho ứng dụng cục bộ.",
            tags="sqlite, database", db_path=self.db_path,
        )
        updated = save_memory(
            self.proj, "decision", "Dùng SQLite WAL",
            "Chọn SQLite WAL kết hợp FTS5 tìm tiếng Việt nhanh.",
            tags="sqlite, fts5", db_path=self.db_path,
        )
        self.assertEqual(first["id"], updated["id"])
        save_memory(self.proj, "bugfix", "Lỗi lock Windows", "Dùng closing(connect()) để giải phóng tệp.", db_path=self.db_path)

        hits_vi = search_memories("tiếng Việt", self.proj, db_path=self.db_path)
        hits_no_diacritic = search_memories("tieng viet", self.proj, db_path=self.db_path)
        self.assertEqual(len(hits_vi), 1)
        self.assertEqual(hits_no_diacritic[0]["id"], updated["id"])

        brief = format_session_brief(self.proj, db_path=self.db_path)
        self.assertIn("Dùng SQLite WAL", brief)
        self.assertIn("Lỗi lock Windows", brief)
        self.assertEqual(len(list_projects(db_path=self.db_path)), 1)
        self.assertTrue(delete_memory(updated["id"], db_path=self.db_path))

        fake_secret = "sk-" + ("A1b2C3d4" * 4)
        with self.assertRaises(ValueError):
            save_memory(self.proj, "gotcha", "Key", f"token={fake_secret}", db_path=self.db_path)

    def test_repo_map_ast_compression_symbol_and_secret_skip(self) -> None:
        (self.proj / ".env").write_text("SECRET=123\n", encoding="utf-8")
        (self.proj / "auth.py").write_text(
            'class AuthService:\n'
            '    def verify_token(self, token: str) -> bool:\n'
            '        # body omitted in repo map\n'
            '        x = token.strip()\n'
            '        return len(x) > 5\n\n'
            'def helper(a: int) -> int:\n'
            '    return a * 2\n',
            encoding="utf-8",
        )
        (self.proj / "ui.ts").write_text(
            'export async function loadAlerts(limit: number): Promise<void> {\n'
            '  console.log(limit);\n'
            '}\n',
            encoding="utf-8",
        )
        rep = build_repo_map(self.proj, focus="auth")
        self.assertTrue(rep["ok"])
        self.assertNotIn(".env", rep["map_text"])
        self.assertIn("AuthService", rep["map_text"])
        self.assertIn("verify_token()", rep["map_text"])
        self.assertIn("loadAlerts", rep["map_text"])
        self.assertLess(rep["map_chars"], rep["raw_chars"])

        sym = extract_symbol(self.proj, "auth.py", "AuthService.verify_token")
        self.assertIn("def verify_token", sym["code"])
        self.assertNotIn("def helper", sym["code"])

        packed = pack_files(self.proj, [".env", "auth.py"])
        self.assertNotIn("SECRET=123", packed["content"])
        self.assertIn("class AuthService", packed["content"])

    def test_init_project_scaffolds_runnable_projects_and_passes_unified_check(self) -> None:
        cli_dir = self.root / "new_cli"
        preview = init_project("python-cli", cli_dir, name="Demo App", apply=False)
        self.assertEqual(preview["mode"], "dry-run")
        self.assertFalse(cli_dir.exists())

        created = init_project("python-cli", cli_dir, name="Demo App", apply=True)
        self.assertEqual(created["mode"], "apply")
        chk = run_unified_check(cli_dir)
        self.assertTrue(chk["ok"], chk)
        proc = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=str(cli_dir), capture_output=True, text=True, check=True,
        )
        self.assertEqual(proc.returncode, 0)

        web_dir = self.root / "new_web"
        init_project("web-ui", web_dir, name="Web Sạch", apply=True)
        web_chk = run_unified_check(web_dir)
        self.assertTrue(web_chk["ok"], web_chk)

    def test_unified_check_catches_ui_and_markdown_issues(self) -> None:
        (self.proj / "bad.html").write_text('<div onClick="x()">Nhấn</div>\n', encoding="utf-8")
        (self.proj / "DOC.md").write_text("# A\n\n### C\n", encoding="utf-8")
        rep = run_unified_check(self.proj)
        self.assertFalse(rep["ok"])
        self.assertGreaterEqual(rep["error_count"], 1)
        self.assertGreaterEqual(rep["warning_count"], 1)

    def test_session_start_hook_and_toolkit_mcp_stdio(self) -> None:
        empty_hook = build_session_start_response({"workspacePaths": [str(self.proj)]}, db_path=self.db_path)
        self.assertEqual(empty_hook, {})
        save_memory(self.proj, "pattern", "Chuẩn UTF-8", "Luôn truyền -X utf8 trên Windows.", db_path=self.db_path)
        hook_out = build_session_start_response({"workspacePaths": [str(self.proj)]}, db_path=self.db_path)
        msg = hook_out["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("Chuẩn UTF-8", msg)

        (self.proj / "app.py").write_text("def ping() -> str:\n    return 'pong'\n", encoding="utf-8")
        with temporary_environment(THAO_TOOLKIT_HOME=str(self.root / "home")):
            init_r = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            self.assertEqual(init_r["result"]["serverInfo"]["name"], "toolkit-memory")
            tools_r = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            names = [t["name"] for t in tools_r["result"]["tools"]]
            self.assertEqual(names, ["memory_save", "memory_search", "repo_map", "project_check", "project_init"])

            save_r = handle_rpc({
                "jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": "memory_save", "arguments": {
                    "project_dir": str(self.proj), "kind": "gotcha", "title": "Port 8000", "body": "Chạy uvicorn ở 8000"
                }},
            })
            self.assertFalse(save_r["result"]["isError"])

            map_r = handle_rpc({
                "jsonrpc": "2.0", "id": 4, "method": "tools/call",
                "params": {"name": "repo_map", "arguments": {"workspace_dir": str(self.proj)}},
            })
            map_body = json.loads(map_r["result"]["content"][0]["text"])
            self.assertTrue(map_body["ok"])
            self.assertIn("def ping()", map_body["map_text"])


if __name__ == "__main__":
    unittest.main()
