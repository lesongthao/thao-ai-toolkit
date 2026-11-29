"""Kiểm thử đơn vị cho Thao AI Toolkit v2.3.0: Preset thương mại, lọc mùi chữ/hộp AI và `tk.py ui`."""

from __future__ import annotations

import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from check import run_unified_check  # noqa: E402
from init_project import init_project  # noqa: E402
from tk import main as tk_main  # noqa: E402


def _load_ui_audit() -> ModuleType:
    """Nạp mô-đun `ui_slop_audit.py` từ `super-frontend-ui`."""
    script = ROOT / "skills" / "super-frontend-ui" / "scripts" / "ui_slop_audit.py"
    spec = importlib.util.spec_from_file_location("ui_slop_audit_v23", script)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ui_audit = _load_ui_audit()


class CommercialUiTests(unittest.TestCase):
    """Kiểm chứng bộ lọc mùi AI Slop nâng cao, 3 CSS preset dựng sẵn và cổng `tk.py ui`."""

    def test_builtin_commercial_presets_pass_audit_zero_findings(self) -> None:
        """Cả 4 bộ CSS preset thương mại phải tự đạt 0 lỗi và 0 cảnh báo trên `ui_slop_audit`."""
        assets_dir = ROOT / "skills" / "super-frontend-ui" / "assets"
        report = ui_audit.scan_ui_tree(assets_dir)
        self.assertTrue(report["ok"], msg=str(report))
        self.assertEqual(report["scanned_files"], 4)
        self.assertEqual(report["findings"], [])

    def test_ui_slop_catches_ai_microcopy_caps_nesting_and_css_anti_patterns(self) -> None:
        """Phát hiện đầy đủ 8 dấu hiệu UI mùi AI: em-dash, chuỗi dot, icon Unicode, ALL-CAPS, lồng thẻ và CSS lỗi thời."""
        with tempfile.TemporaryDirectory(prefix="thao-ui-slop-") as tmp:
            base = Path(tmp)
            (base / "BadPanel.tsx").write_text(
                "export function BadPanel() {\n"
                "  return (\n"
                '    <div className="v93-card">\n'
                '      <div className="v16-jp-hero-bay">\n'
                '        <span className="v16-pill">JACKPOT CHÍNH NÈ</span>\n'
                '        <span className="v16-badge">Tốc độ · Độ trễ · Trạng thái</span>\n'
                "      </div>\n"
                '      <p>Cảnh báo hệ thống — chưa tối ưu</p>\n'
                '      <span>{\'---\'}</span>\n'
                '      <button type="button" className="ui-btn">☀ SÁNG</button>\n'
                "    </div>\n"
                "  );\n"
                "}\n",
                encoding="utf-8",
            )
            (base / "bad.css").write_text(
                "body { font-family: Segoe UI, sans-serif; color: #fff !important; }\n"
                ".a { bg: red !important; } .b { margin: 0 !important; } .c { padding: 0 !important; }\n"
                ".glow { text-shadow: 0 2px 14px rgba(250, 204, 21, 0.25); }\n",
                encoding="utf-8",
            )
            report = ui_audit.scan_ui_tree(base)
            self.assertFalse(report["ok"])
            rules = {item["rule"] for item in report["findings"]}
            for expected in (
                "AI_EM_DASH_MICROCOPY",
                "AI_DOT_SEPARATOR_SOUP",
                "AI_UNICODE_PSEUDO_ICON",
                "AI_ALL_CAPS_SCREAMING",
                "CARD_NESTING_SOUP",
                "CSS_IMPORTANT_OVERUSE",
                "CSS_RAW_SYSTEM_FONT",
                "CSS_GLOW_GRADIENT_SOUP",
            ):
                self.assertIn(expected, rules, msg=f"Thiếu rule {expected} trong {rules}")

    def test_clean_commercial_tsx_and_css_with_acronyms_passes(self) -> None:
        """Giao diện phẳng sạch (dù chú thích code có em-dash hay có nhãn ngắn API) phải đạt 100%."""
        with tempfile.TemporaryDirectory(prefix="thao-ui-clean-") as tmp:
            base = Path(tmp)
            (base / "CleanPanel.tsx").write_text(
                "// Chú thích nội bộ — bỏ qua khi kiểm tra UI\n"
                "export function CleanPanel() {\n"
                "  return (\n"
                '    <section className="ui-shell">\n'
                '      <h1>Trạng thái hệ thống</h1>\n'
                '      <span className="badge">API</span>\n'
                '      <p>Chưa có dữ liệu</p>\n'
                '      <button type="button" className="ui-btn ui-btn-primary focus-visible:ring-2">Bắt đầu tất cả</button>\n'
                "    </section>\n"
                "  );\n"
                "}\n",
                encoding="utf-8",
            )
            (base / "tokens.css").write_text(
                ":root { --font-sans: 'Plus Jakarta Sans', 'Inter', sans-serif; }\n"
                "body { font-family: var(--font-sans); color: #0f172a; }\n",
                encoding="utf-8",
            )
            report = ui_audit.scan_ui_tree(base)
            self.assertTrue(report["ok"], msg=str(report))
            self.assertEqual(report["findings"], [])

    def test_preset_list_install_and_tk_ui_cli(self) -> None:
        """Kiểm tra liệt kê, cài đặt thử/thật preset và subcommand `tk.py ui`."""
        presets = ui_audit.list_presets()
        self.assertTrue(presets["ok"])
        names = {p["name"] for p in presets["presets"]}
        self.assertEqual(names, {"linear-dark", "stripe-editorial", "industrial-ops", "showcase-concierge"})

        with tempfile.TemporaryDirectory(prefix="thao-ui-preset-") as tmp:
            proj = Path(tmp)
            dest_css = proj / "src" / "tokens.css"
            dry = ui_audit.install_preset("showcase-concierge", dest_css, apply=False)
            self.assertEqual(dry["mode"], "dry-run")
            self.assertFalse(dest_css.exists())

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_install = tk_main(["ui", "install", "--preset", "showcase-concierge", "--dest", str(dest_css), "--apply"])
                rc_audit = tk_main(["ui", "audit", "--root", str(proj), "--json"])
            self.assertEqual(rc_install, 0)
            self.assertEqual(rc_audit, 0)
            self.assertTrue(dest_css.is_file())

    def test_init_project_web_ui_passes_strict_unified_check(self) -> None:
        """Mẫu `web-ui` sinh từ `init_project.py` phải đạt `run_unified_check(..., strict=True)` với 0 lỗi."""
        with tempfile.TemporaryDirectory(prefix="thao-web-init-") as tmp:
            web_dir = Path(tmp) / "commercial_web"
            init_project("web-ui", web_dir, name="Studio Dashboard", apply=True)
            chk = run_unified_check(web_dir, strict=True)
            self.assertTrue(chk["ok"], msg=str(chk))
            self.assertEqual(chk["error_count"], 0)
            self.assertEqual(chk["warning_count"], 0)

    def test_init_project_concierge_demo_passes_strict_and_server_tests(self) -> None:
        """Mẫu `concierge-demo` sinh từ `init_project.py` phải đạt `--strict` và vượt qua bộ test HTTP offline."""
        with tempfile.TemporaryDirectory(prefix="thao-concierge-init-") as tmp:
            demo_dir = Path(tmp) / "concierge_app"
            init_project("concierge-demo", demo_dir, name="AI Trip Concierge", apply=True)
            chk = run_unified_check(demo_dir, strict=True)
            self.assertTrue(chk["ok"], msg=str(chk))
            self.assertEqual(chk["error_count"], 0)
            self.assertEqual(chk["warning_count"], 0)
            proc = subprocess.run(
                [sys.executable, "-X", "utf8", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
                cwd=str(demo_dir),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
