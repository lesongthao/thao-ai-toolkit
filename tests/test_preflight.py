"""Kiểm thử đơn vị cho công cụ kiểm tra tiền bàn giao preflight_check.py và danh mục 0.3.0."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
from types import ModuleType
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "skills" / "thao-qa" / "scripts" / "preflight_check.py"


def _load_preflight() -> ModuleType:
    spec = importlib.util.spec_from_file_location("preflight_check", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = _load_preflight()
        self.tmp = tempfile.TemporaryDirectory(prefix="thao-preflight-")
        self.addCleanup(self.tmp.cleanup)
        self.proj = Path(self.tmp.name)

    def test_clean_typed_file_passes(self) -> None:
        (self.proj / "clean.py").write_text(
            "def add(a: int, b: int) -> int:\n    return a + b\n",
            encoding="utf-8",
        )
        res = self.mod.run_preflight(self.proj, max_lines=600, require_types=True)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["errors"], [])

        (self.proj / "medium.py").write_text("# line\n" * 420, encoding="utf-8")
        long_fn = "def big_fn(x: int) -> int:\n" + ("    x += 1\n" * 62) + "    return x\n"
        (self.proj / "long_func.py").write_text(long_fn, encoding="utf-8")
        (self.proj / "tests").mkdir(exist_ok=True)
        (self.proj / "tests" / "test_long.py").write_text("# line\n" * 620, encoding="utf-8")
        med = self.mod.run_preflight(self.proj)
        self.assertTrue(med["ok"], med)
        self.assertTrue(any("400 dòng" in w for w in med["warnings"]))
        self.assertTrue(any("60 dòng" in w and "big_fn" in w for w in med["warnings"]))

    def test_exceeding_line_limit_and_missing_types_flagged(self) -> None:
        (self.proj / "long.py").write_text("x = 1\n" * 12 + "def untyped(a):\n    return a\n", encoding="utf-8")
        res = self.mod.run_preflight(self.proj, max_lines=10, require_types=True)
        self.assertFalse(res["ok"])
        self.assertEqual(len(res["errors"]), 2)

    def test_hardcoded_secret_detected(self) -> None:
        fake_key = "sk-" + ("A1b2C3d4" * 4)
        (self.proj / "cfg.py").write_text(f"API_KEY = {fake_key!r}\n", encoding="utf-8")
        res = self.mod.run_preflight(self.proj)
        self.assertFalse(res["ok"])
        self.assertTrue(any("openai_key" in err for err in res["errors"]))


if __name__ == "__main__":
    unittest.main()
