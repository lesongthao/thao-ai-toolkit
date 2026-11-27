"""Kiểm thử đơn vị cho Thao AI Toolkit v2.4.0: Dọn rác 3 tầng (`janitor.py`), khóa Git `ls-files` và `deadcode_scan.py`."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import deadcode_scan  # noqa: E402
import janitor  # noqa: E402
from tk import main as tk_main  # noqa: E402


def _git_ok() -> bool:
    """Kiểm tra hệ thống có sẵn `git` trên PATH hay không."""
    return shutil.which("git") is not None


class JanitorAndDeadcodeTests(unittest.TestCase):
    """Kiểm chứng an toàn xóa bộ đệm/bản dựng, khóa chống xóa tệp Git tracked và phát hiện mã thừa."""

    def test_cache_and_build_dry_run_vs_apply_and_tier_guard(self) -> None:
        """Mặc định dry-run không xóa; `--tier all --apply` bị chặn; `--tier cache/build --apply` xóa chuẩn xác."""
        with tempfile.TemporaryDirectory(prefix="thao-janitor-") as tmp:
            proj = Path(tmp)
            (proj / "__pycache__").mkdir()
            (proj / "__pycache__" / "mod.cpython-312.pyc").write_bytes(b"0" * 512)
            (proj / "out").mkdir()
            (proj / "out" / "bundle.exe").write_bytes(b"1" * 1024)
            (proj / "src").mkdir()
            (proj / "src" / "main.py").write_text("print('keep')\n", encoding="utf-8")

            dry = janitor.run_janitor(proj, tier="all", apply=False)
            self.assertEqual(dry["mode"], "dry-run")
            self.assertTrue((proj / "__pycache__").exists())
            self.assertTrue((proj / "out" / "bundle.exe").exists())

            with self.assertRaises(ValueError):
                janitor.run_janitor(proj, tier="all", apply=True)
            with self.assertRaises(ValueError):
                janitor.run_janitor(proj, tier="deadcode", apply=True)

            res_cache = janitor.run_janitor(proj, tier="cache", apply=True)
            self.assertFalse((proj / "__pycache__").exists())
            self.assertTrue((proj / "out" / "bundle.exe").exists())
            self.assertGreaterEqual(res_cache["freed_bytes"], 512)

            res_build = janitor.run_janitor(proj, tier="build", apply=True)
            self.assertFalse((proj / "out").exists())
            self.assertTrue((proj / "src" / "main.py").is_file())
            self.assertGreaterEqual(res_build["freed_bytes"], 1024)

    def test_git_ls_files_guard_protects_tracked_files_inside_out(self) -> None:
        """Nếu `out/` vô tình chứa tệp đã `git add`, `janitor` bắt buộc chặn xóa để bảo vệ mã nguồn."""
        if not _git_ok():
            self.skipTest("Thiếu git trên PATH")
        with tempfile.TemporaryDirectory(prefix="thao-janitor-git-") as tmp:
            repo = Path(tmp)
            (repo / "out").mkdir()
            tracked_fp = repo / "out" / "keep_me.txt"
            tracked_fp.write_text("do not delete\n", encoding="utf-8")
            for cmd in (
                ["git", "init"],
                ["git", "config", "user.email", "t@example.com"],
                ["git", "config", "user.name", "Tester"],
                ["git", "add", "-f", "out/keep_me.txt"],
                ["git", "commit", "-m", "track out file"],
            ):
                subprocess.run(cmd, cwd=repo, check=True, capture_output=True, text=True)

            res = janitor.run_janitor(repo, tier="build", apply=True)
            self.assertEqual(res["deleted"], [])
            self.assertEqual(len(res["blocked"]), 1)
            self.assertIn("tracked", res["blocked"][0])
            self.assertTrue(tracked_fp.is_file())

    def test_dormant_env_detection_and_explicit_include_env_flag(self) -> None:
        """Phát hiện `.venv` của dự án cũ không chạm >14 ngày và yêu cầu `--include-env` mới xóa."""
        with tempfile.TemporaryDirectory(prefix="thao-dormant-") as tmp:
            ws = Path(tmp)
            old_lab = ws / "Lab01"
            (old_lab / ".venv").mkdir(parents=True)
            (old_lab / ".venv" / "weights.bin").write_bytes(b"x" * 2048)
            src_py = old_lab / "app.py"
            src_py.write_text("x = 1\n", encoding="utf-8")
            old_ts = time.time() - (25 * 86400)
            os.utime(src_py, (old_ts, old_ts))

            scan = janitor.run_janitor(ws, tier="dormant", dormant_days=14, min_dormant_bytes=1024)
            self.assertEqual(len(scan["tiers"]["dormant"]["items"]), 1)

            with self.assertRaises(ValueError):
                janitor.run_janitor(ws, tier="dormant", dormant_days=14, include_env=False, apply=True, min_dormant_bytes=1024)

            cleaned = janitor.run_janitor(ws, tier="dormant", dormant_days=14, include_env=True, apply=True, min_dormant_bytes=1024)
            self.assertEqual(len(cleaned["deleted"]), 1)
            self.assertFalse((old_lab / ".venv").exists())

    def test_deadcode_scan_detects_orphans_clutter_handoffs_and_unused_deps(self) -> None:
        """Điểm mặt đúng module mồ côi, tệp vá tạm, handoff cũ và thư viện khai báo thừa mà không báo giả."""
        with tempfile.TemporaryDirectory(prefix="thao-deadcode-") as tmp:
            proj = Path(tmp)
            (proj / "src").mkdir()
            (proj / ".github").mkdir()
            (proj / "docs").mkdir()
            (proj / "pyproject.toml").write_text(
                '[project]\nname = "demo"\ndependencies = ["requests>=2.31", "unused-phantom-pkg>=0.1"]\n',
                encoding="utf-8",
            )
            (proj / "package.json").write_text(
                json.dumps({"dependencies": {"zod": "^3.22.0", "ghost-js-lib": "^1.0.0"}}),
                encoding="utf-8",
            )
            (proj / "src" / "main.py").write_text("import requests\nfrom . import used_helper\n", encoding="utf-8")
            (proj / "src" / "used_helper.py").write_text("def ok() -> int:\n    return 1\n", encoding="utf-8")
            (proj / "src" / "orphan_calc.py").write_text("def forgotten() -> int:\n    return 0\n", encoding="utf-8")
            (proj / "src" / "index.ts").write_text("import { z } from 'zod';\nexport const s = z.string();\n", encoding="utf-8")
            (proj / ".github" / "v08-transform.mjs").write_text("// old patch\n", encoding="utf-8")

            h_old = proj / "docs" / "HANDOFF_20261120.md"
            h_new = proj / "docs" / "HANDOFF_20261128.md"
            h_old.write_text("# Old\n", encoding="utf-8")
            h_new.write_text("# New\n", encoding="utf-8")
            now = time.time()
            os.utime(h_old, (now - 3600, now - 3600))
            os.utime(h_new, (now, now))

            rep = deadcode_scan.scan_deadcode(proj)
            self.assertIn("src/orphan_calc.py", rep["orphan_files"])
            self.assertNotIn("src/main.py", rep["orphan_files"])
            self.assertNotIn("src/used_helper.py", rep["orphan_files"])
            self.assertIn(".github/v08-transform.mjs", rep["clutter_files"])
            self.assertIn("docs/HANDOFF_20261120.md", rep["clutter_files"])
            self.assertNotIn("docs/HANDOFF_20261128.md", rep["clutter_files"])
            self.assertIn("pyproject.toml: unused-phantom-pkg", rep["unused_deps"])
            self.assertIn("package.json: ghost-js-lib", rep["unused_deps"])

    def test_tk_clean_cli_json_and_build_apply(self) -> None:
        """Kiểm tra tích hợp dòng lệnh `tk.py clean` xuất JSON và xóa thư mục `dist/`."""
        with tempfile.TemporaryDirectory(prefix="thao-tk-clean-") as tmp:
            proj = Path(tmp)
            (proj / "dist").mkdir()
            (proj / "dist" / "app.js").write_text("console.log(1);\n", encoding="utf-8")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc1 = tk_main(["clean", "--root", str(proj), "--json"])
            self.assertEqual(rc1, 0)
            parsed = json.loads(buf.getvalue())
            self.assertEqual(parsed["mode"], "dry-run")

            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = tk_main(["clean", "--root", str(proj), "--tier", "build", "--apply"])
            self.assertEqual(rc2, 0)
            self.assertFalse((proj / "dist").exists())


if __name__ == "__main__":
    unittest.main()
