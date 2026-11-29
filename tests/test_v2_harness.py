"""Kiểm thử chuyên sâu cho kiến trúc Thao AI Toolkit 2.0: Tiered Memory, PageRank Repo-Map, Git `--changed`, Hooks Doctor & `tk.py`."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from tools.check import run_unified_check
from tools.doctor import validate_hooks_file
from tools.memory_hook import build_session_start_response
from tools.memory_store import (
    format_session_brief,
    save_handoff,
    save_memory,
    search_memories,
    set_memory_pin,
)
from tools.repo_map import build_repo_map, outline_file
from tools.tk import main as tk_main
from tools.workspace_hub import build_workspace_radar
from tests.support import temporary_environment

ROOT = Path(__file__).resolve().parents[1]


def _load_md_audit() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "md_quality_v2", ROOT / "skills" / "super-markdown-docs" / "scripts" / "md_quality_check.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ToolkitV2HarnessTests(unittest.TestCase):
    """Xác minh toàn bộ cải tiến thực nghiệm của bản 2.0 trên kho Git và SQLite tạm cô lập."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="thao-v2-test-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.proj = self.base / "repo_app"
        self.proj.mkdir()
        self.db_path = self.base / "home" / "memory.db"
        self.enterContext(temporary_environment(THAO_TOOLKIT_HOME=str(self.db_path.parent)))

    def _init_git_repo(self, path: Path) -> None:
        subprocess.run(["git", "init"], cwd=str(path), capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(path), capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=str(path), capture_output=True, check=True)

    def test_v1_sqlite_schema_migrates_without_losing_rows_and_supersedes_handoffs(self) -> None:
        """CSDL v1.0 cũ phải được nâng cấp an toàn sang v2.0 mà giữ nguyên 100% bản ghi và lọc bỏ handoff lỗi thời."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(str(self.db_path))) as conn:
            conn.executescript(
                """
                CREATE TABLE memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_key TEXT NOT NULL,
                    project_name TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    title TEXT NOT NULL,
                    body TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(project_key, kind, title)
                );
                """
            )
            from tools.memory_store import project_identity
            pkey, pname = project_identity(self.proj)
            conn.execute(
                "INSERT INTO memories(project_key, project_name, kind, title, body, tags, created_at, updated_at) "
                "VALUES (?, ?, 'decision', 'Handoff 25/11', 'PR24 đang chờ chạy kiểm thử CI', 'handoff', '2026-11-25T10:00:00+00:00', '2026-11-25T10:00:00+00:00')",
                (pkey, pname),
            )
            conn.execute(
                "INSERT INTO memories(project_key, project_name, kind, title, body, tags, created_at, updated_at) "
                "VALUES (?, ?, 'decision', 'Kiến trúc lưu trữ', 'Luôn dùng SQLite WAL kèm contextlib.closing trên Windows để tránh khóa tệp.', 'sqlite', '2026-11-25T11:00:00+00:00', '2026-11-25T11:00:00+00:00')",
                (pkey, pname),
            )
            conn.commit()

        self._init_git_repo(self.proj)
        (self.proj / "app.py").write_text("def run() -> int:\n    return 0\n", encoding="utf-8")
        subprocess.run(["git", "add", "."], cwd=str(self.proj), capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "init"], cwd=str(self.proj), capture_output=True, check=True)

        # Lưu 2 bản handoff liên tiếp: bản thứ nhất phải tự chuyển sang superseded
        h1 = save_handoff(self.proj, "PR24 đang review", next_steps="Đợi duyệt", title="Handoff v2 A", db_path=self.db_path)
        h2 = save_handoff(
            self.proj,
            "PR24 đã merge thành công vào nhánh chính với đầy đủ 309 bài kiểm thử tự động xanh",
            next_steps="Triển khai thử nghiệm Gate 3 trên 8 tài khoản thực tế",
            title="Handoff v2 B",
            db_path=self.db_path,
        )
        self.assertNotEqual(h1["id"], h2["id"])
        set_memory_pin(2, pinned=True, db_path=self.db_path)

        active_items = search_memories("", self.proj, limit=10, db_path=self.db_path)
        active_titles = [it["title"] for it in active_items]
        self.assertIn("Handoff v2 B", active_titles)
        self.assertNotIn("Handoff v2 A", active_titles)

        all_items = search_memories("", self.proj, limit=10, include_archived=True, db_path=self.db_path)
        self.assertEqual(len(all_items), 4)

        brief = format_session_brief(self.proj, db_path=self.db_path)
        self.assertIn("[BÀN GIAO] Handoff v2 B", brief)
        self.assertIn("Git:", brief)
        self.assertIn("8 tài khoản thực tế", brief)  # Không bị cắt cụt ở 130 ký tự
        self.assertNotIn("Handoff 25/11", brief)  # Handoff cũ bị loại khỏi brief đầu phiên
        self.assertIn("[GHIM/decision] Kiến trúc lưu trữ", brief)

    def test_pagerank_repo_map_prioritizes_imported_core_over_noisy_leaf_script(self) -> None:
        """Mô-đun lõi được nhiều tệp import phải xếp trên script phụ trợ chứa hàng chục hàm `_private`."""
        (self.proj / "src").mkdir()
        (self.proj / "scripts").mkdir()
        (self.proj / "src" / "domain_core.py").write_text(
            '"""Mô-đun nghiệp vụ trung tâm."""\n\n'
            "class IncidentEngine:\n"
            '    """Động cơ phát hiện sự cố đa khung hình."""\n'
            "    def evaluate(self, score: float) -> bool:\n"
            "        return score > 0.8\n",
            encoding="utf-8",
        )
        for idx in range(4):
            (self.proj / "src" / f"service_{idx}.py").write_text(
                f"from src.domain_core import IncidentEngine\n\ndef handle_{idx}() -> bool:\n    return IncidentEngine().evaluate(0.9)\n",
                encoding="utf-8",
            )
        noisy_helpers = "\n".join(f"def _helper_{i}(x: int) -> int:\n    return x + {i}\n" for i in range(25))
        (self.proj / "scripts" / "log_helper.py").write_text(noisy_helpers, encoding="utf-8")

        rep = build_repo_map(self.proj, max_chars=4000)
        self.assertTrue(rep["ok"])
        pos_core = rep["map_text"].find("src/domain_core.py")
        pos_noisy = rep["map_text"].find("scripts/log_helper.py")
        self.assertGreaterEqual(pos_core, 0)
        self.assertTrue(pos_noisy == -1 or pos_core < pos_noisy)

        out = outline_file(self.proj, "src/domain_core.py")
        self.assertIn("class IncidentEngine", out["outline"])
        self.assertIn("Động cơ phát hiện sự cố", out["outline"])

    def test_git_ignored_build_dirs_and_changed_only_check_gate(self) -> None:
        """`check.py` phải bỏ qua `.vite/` + `out/` bị `.gitignore` chặn và hỗ trợ `--changed` chuẩn xác."""
        self._init_git_repo(self.proj)
        (self.proj / ".gitignore").write_text("out/\n.vite/\n", encoding="utf-8")
        # Tệp di sản dài 620 dòng đã commit từ trước (vượt chuẩn 600)
        (self.proj / "legacy_big.py").write_text("x = 1\n" * 620, encoding="utf-8")
        # Tạo rác giả lập gói đóng gói trong `.vite/` và `out/`
        (self.proj / ".vite" / "build").mkdir(parents=True)
        (self.proj / ".vite" / "build" / "bundle.css").write_text(".x { outline: none; transition: all 1s; }\n", encoding="utf-8")
        (self.proj / "out").mkdir()
        (self.proj / "out" / "bad.html").write_text('<div onClick="boom()">Bad</div>\n', encoding="utf-8")
        subprocess.run(["git", "add", ".gitignore", "legacy_big.py"], cwd=str(self.proj), capture_output=True, check=True)
        subprocess.run(["git", "commit", "-m", "legacy base"], cwd=str(self.proj), capture_output=True, check=True)

        # Quét toàn kho sẽ bắt legacy_big.py nhưng TUYỆT ĐỐI KHÔNG bắt `.vite/` hay `out/`
        full_rep = run_unified_check(self.proj)
        self.assertFalse(full_rep["ok"])
        self.assertEqual(full_rep["error_count"], 1)
        self.assertIn("legacy_big.py", full_rep["errors"][0])

        # Thêm 1 tệp mới sạch chuẩn: chạy `--changed` phải ĐẠT 100% (chỉ quét tệp mới sửa)
        (self.proj / "clean_feature.py").write_text(
            'def compute_score(val: float) -> float:\n    """Tính điểm chuẩn hóa."""\n    return round(val * 2.0, 2)\n',
            encoding="utf-8",
        )
        changed_rep = run_unified_check(self.proj, changed_only=True)
        self.assertTrue(changed_rep["ok"], changed_rep)
        self.assertEqual(changed_rep["mode"], "changed")
        self.assertEqual(changed_rep["scanned_files"], 1)

    def test_md_quality_does_not_self_flag_rule_files_or_negated_examples(self) -> None:
        """Tệp `AGENTS.md` và câu phủ định trích dẫn cụm từ cấm không được bị báo giả `AI_FOOTPRINT`."""
        md_mod = _load_md_audit()
        (self.proj / "AGENTS.md").write_text(
            "# Quy tắc\n\nTuyệt đối không viết cụm từ \"tình huống giả định\" hay \"ý kiến giả định\".\n",
            encoding="utf-8",
        )
        (self.proj / "zero-ai-footprint-engineering-prose.md").write_text(
            "# Cẩm nang khử văn mẫu\n\n- Cấm cụm từ rào đón \"Theo tình huống giả định...\"\n",
            encoding="utf-8",
        )
        (self.proj / "GUIDE.md").write_text(
            "# Hướng dẫn biên tập\n\n## Khử văn phong rào đón\n\nLoại bỏ cụm \"cần người làm xác nhận\" khỏi báo cáo.\n",
            encoding="utf-8",
        )
        clean_res = md_mod.scan_markdown_tree(self.proj)
        self.assertTrue(clean_res["ok"], clean_res)

        (self.proj / "REPORT.md").write_text(
            "# Báo cáo\n\nTrong tình huống giả định này, hệ thống đạt 99%.\n",
            encoding="utf-8",
        )
        dirty_res = md_mod.scan_markdown_tree(self.proj)
        self.assertFalse(dirty_res["ok"])
        self.assertEqual(dirty_res["findings"][0]["rule"], "AI_FOOTPRINT")

    def test_hooks_validator_and_tk_unified_cli(self) -> None:
        """`validate_hooks_file` bắt đúng lỗi lồng `PreInvocation` và `tk.py` chạy thông suốt mọi lệnh chính."""
        broken_hooks = self.proj / ".agents" / "hooks.json"
        broken_hooks.parent.mkdir(parents=True)
        broken_hooks.write_text(
            json.dumps({"PreInvocation": [{"hooks": [{"type": "command", "command": "python log.py"}]}]}),
            encoding="utf-8",
        )
        issues = validate_hooks_file(broken_hooks)
        self.assertEqual(len(issues), 1)
        self.assertIn("PreInvocation", issues[0])

        valid_hooks = self.proj / "valid_hooks.json"
        valid_hooks.write_text(
            json.dumps({
                "SessionStart": [{"type": "command", "command": "python memory_hook.py"}],
                "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "python guard.py"}]}],
            }),
            encoding="utf-8",
        )
        self.assertEqual(validate_hooks_file(valid_hooks), [])

        (self.proj / "hello.py").write_text('def hi(name: str) -> str:\n    """Chào."""\n    return name\n', encoding="utf-8")
        with temporary_environment(THAO_TOOLKIT_HOME=str(self.base / "home")):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_map = tk_main(["map", "--root", str(self.proj)])
                rc_ho = tk_main(["handoff", "--project", str(self.proj), "--summary", "Xong CLI tk", "--next", "Chạy test"])
                rc_br = tk_main(["brief", "--project", str(self.proj)])
            out_txt = buf.getvalue()
            self.assertEqual((rc_map, rc_ho, rc_br), (0, 0, 0))
            self.assertIn("hello.py", out_txt)
            self.assertIn("Xong CLI tk", out_txt)

    def test_umbrella_workspace_hub_radar_brief_and_changed_check(self) -> None:
        """Không gian mẹ chứa 2+ kho Git con phải tự gom ký ức đầu phiên, trả Radar và check `--changed` theo kho dirty."""
        hub = self.base / "AI_Umbrella"
        repo_a = hub / "5_Build" / "alpha"
        repo_b = hub / "1_Lab" / "beta"
        repo_a.mkdir(parents=True)
        repo_b.mkdir(parents=True)
        for rp in (repo_a, repo_b):
            self._init_git_repo(rp)
            (rp / "app.py").write_text('def ok() -> int:\n    """OK."""\n    return 1\n', encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=str(rp), capture_output=True, check=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=str(rp), capture_output=True, check=True)

        save_handoff(repo_a, "Đã chốt module A", next_steps="Kiểm thử Alpha", db_path=self.db_path)
        save_memory(repo_b, "decision", "Cấu hình Beta", "Dùng ngưỡng 0.85 cho đánh giá Beta.", db_path=self.db_path)

        # Tạo 1 tệp lỗi vượt 600 dòng ở repo_a (dirty) nhưng repo_b vẫn sạch
        (repo_a / "too_long.py").write_text("x = 1\n" * 605, encoding="utf-8")

        hook_resp = build_session_start_response({"workspacePaths": [str(hub)]}, db_path=self.db_path)
        msg = hook_resp["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("5_Build/alpha", msg)
        self.assertIn("1_Lab/beta", msg)

        radar = build_workspace_radar(hub, db_path=self.db_path)
        self.assertEqual(radar["project_count"], 2)
        self.assertEqual(radar["dirty_projects"], ["5_Build/alpha"])

        umap = build_repo_map(hub)
        self.assertEqual(umap["mode"], "umbrella")
        self.assertIn("5_Build/alpha", umap["map_text"])

        uck = run_unified_check(hub, changed_only=True)
        self.assertFalse(uck["ok"])
        self.assertEqual(uck["mode"], "umbrella-changed")
        self.assertTrue(any("5_Build/alpha" in err and "too_long.py" in err for err in uck["errors"]))


if __name__ == "__main__":
    unittest.main()
