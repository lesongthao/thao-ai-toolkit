"""Bài kiểm thử tự động cho game_craft_audit.py và kiểm tra vệ sinh TypeScript/bằng chứng trong preflight_check.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]


def _load_script(rel_path: str, module_name: str) -> ModuleType:
    """Nạp mô-đun script độc lập từ đường dẫn tương đối trong kho toolkit."""
    script_path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


game_audit = _load_script("skills/super-creative-3d-game/scripts/game_craft_audit.py", "game_craft_audit")
preflight = _load_script("skills/thao-qa/scripts/preflight_check.py", "preflight_check_hygiene")


class GameCraftAndHygieneTests(unittest.TestCase):
    """Kiểm chứng quy tắc cô lập lõi game 3D, bẫy focus/cheat/CSS và vệ sinh nộp bài."""

    def test_clean_game_project_passes(self) -> None:
        """Dự án có src/core thuần khiết, input loại trừ checkbox/range và CSS sạch phải đạt."""
        with tempfile.TemporaryDirectory(prefix="thao-game-clean-") as tmp:
            base = Path(tmp)
            (base / "src" / "core").mkdir(parents=True)
            (base / "src" / "browser").mkdir(parents=True)
            (base / "src" / "core" / "math.ts").write_text(
                "export const dist = (a: number, b: number): number => Math.hypot(a, b);\n",
                encoding="utf-8",
            )
            (base / "src" / "browser" / "input.ts").write_text(
                "window.addEventListener('keydown', e => {\n"
                "  if (e.target instanceof HTMLInputElement && !['checkbox', 'range'].includes(e.target.type)) return;\n"
                "});\n",
                encoding="utf-8",
            )
            (base / "src" / "browser" / "style.css").write_text(
                ".nav-tab { transition: opacity 0.2s ease; }\n",
                encoding="utf-8",
            )
            report = game_audit.audit_game_project(base)
            self.assertTrue(report["ok"], msg=str(report))
            self.assertEqual(report["findings"], [])

    def test_game_audit_catches_core_leak_focus_godmode_css_and_failure_png(self) -> None:
        """Phát hiện đủ 5 lỗi: lõi import Three/Math.random, ảnh lỗi tạm, focus trap, invuln blink và transition all."""
        with tempfile.TemporaryDirectory(prefix="thao-game-bad-") as tmp:
            base = Path(tmp)
            (base / "src" / "core").mkdir(parents=True)
            (base / "src" / "browser").mkdir(parents=True)
            (base / "docs" / "proof" / "phase-4").mkdir(parents=True)

            (base / "src" / "core" / "bad.ts").write_text(
                "import * as THREE from 'three';\nconst r = Math.random();\n",
                encoding="utf-8",
            )
            (base / "src" / "browser" / "input.ts").write_text(
                "if (e.target instanceof HTMLInputElement) return;\n",
                encoding="utf-8",
            )
            (base / "src" / "browser" / "cheats.ts").write_text(
                "s.player.invuln = Math.max(s.player.invuln, 10);\n",
                encoding="utf-8",
            )
            (base / "src" / "browser" / "style.css").write_text(
                "button { transition: all 0.2s ease; }\n",
                encoding="utf-8",
            )
            (base / "docs" / "proof" / "phase-4" / "browser-failure.png").write_bytes(b"png")

            report = game_audit.audit_game_project(base)
            self.assertFalse(report["ok"])
            rules = {item["rule"] for item in report["findings"]}
            self.assertIn("CORE_IMPORTS_BROWSER", rules)
            self.assertIn("STALE_FAILURE_ARTIFACT", rules)
            self.assertIn("INPUT_FOCUS_SWALLOW", rules)
            self.assertIn("GODMODE_INVULN_BLINK", rules)
            self.assertIn("TRANSITION_ALL_CSS", rules)

    def test_preflight_flags_ts_over_limit_and_stale_docs_png(self) -> None:
        """Preflight phải bắt tệp TypeScript vượt giới hạn dòng và cảnh báo ảnh lỗi tạm trong docs/."""
        with tempfile.TemporaryDirectory(prefix="thao-pre-ts-") as tmp:
            base = Path(tmp)
            (base / "src").mkdir()
            (base / "docs" / "proof").mkdir(parents=True)
            (base / "src" / "big.ts").write_text("export const x = 1;\n" * 15, encoding="utf-8")
            (base / "docs" / "proof" / "browser-failure.png").write_bytes(b"png")

            report = preflight.run_preflight(base, max_lines=10)
            self.assertFalse(report["ok"])
            self.assertTrue(any("src/big.ts" in err for err in report["errors"]))
            self.assertTrue(any("browser-failure.png" in warn for warn in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
