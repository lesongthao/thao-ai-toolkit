"""Bài kiểm thử tự động cho hai công cụ kiểm toán Markdown (md_quality_check) và Giao diện (ui_slop_audit)."""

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


md_audit = _load_script("skills/super-markdown-docs/scripts/md_quality_check.py", "md_quality_check")
ui_audit = _load_script("skills/super-frontend-ui/scripts/ui_slop_audit.py", "ui_slop_audit")


class MarkdownAndUiAuditTests(unittest.TestCase):
    """Kiểm chứng khả năng bắt lỗi chính xác của md_quality_check và ui_slop_audit."""

    def test_clean_markdown_with_quoted_mermaid_passes(self) -> None:
        """Tài liệu chuẩn cấp tiêu đề và bọc ngoặc kép nhãn Mermaid phải đạt 100%."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "ARCHITECTURE.md"
            doc.write_text(
                "# Kiến trúc Hệ thống\n\n"
                "## Luồng dữ liệu cảm biến\n\n"
                "```mermaid\n"
                "flowchart LR\n"
                '    A["Cảm biến INA219 (3.3V)"] --> B["Máy chủ FastAPI"]\n'
                "```\n",
                encoding="utf-8",
            )
            report = md_audit.scan_markdown_tree(Path(tmp))
            self.assertTrue(report["ok"], msg=str(report))
            self.assertEqual(report["findings"], [])

    def test_markdown_catches_ai_hedging_and_unquoted_mermaid(self) -> None:
        """Phát hiện cụm từ rào đón AI, nhảy cấp tiêu đề và nhãn Mermaid quên ngoặc kép."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "BAD.md"
            doc.write_text(
                "# Báo cáo\n\n"
                "### Nhảy cóc qua H2\n\n"
                "Theo tình huống giả định, cần người làm xác nhận lại số liệu.\n\n"
                "```mermaid\n"
                "flowchart TD\n"
                "    Node1[ESP32-S3 (3.3V)] --> Node2[Server]\n"
                "```\n",
                encoding="utf-8",
            )
            report = md_audit.scan_markdown_tree(Path(tmp))
            self.assertFalse(report["ok"])
            rules = {item["rule"] for item in report["findings"]}
            self.assertIn("HEADING_JUMP", rules)
            self.assertIn("AI_FOOTPRINT", rules)
            self.assertIn("MERMAID_UNQUOTED_SPECIAL", rules)

    def test_clean_accessible_ui_component_passes(self) -> None:
        """Component dùng thẻ ngữ nghĩa <button>, focus-visible và bảng màu sạch phải đạt."""
        with tempfile.TemporaryDirectory() as tmp:
            comp = Path(tmp) / "TelemetryCard.tsx"
            comp.write_text(
                "export function ActionBtn() {\n"
                "  return (\n"
                '    <button type="button" className="bg-blue-600 text-white outline-none focus-visible:ring-2 transition-colors">\n'
                '      <img src="/ok.svg" alt="" width={16} height={16} />\n'
                "      Lưu cấu hình\n"
                "    </button>\n"
                "  );\n"
                "}\n",
                encoding="utf-8",
            )
            report = ui_audit.scan_ui_tree(Path(tmp))
            self.assertTrue(report["ok"], msg=str(report))

    def test_ui_audit_flags_slop_and_accessibility_violations(self) -> None:
        """Phát hiện <div onClick>, mất viền focus, ảnh thiếu alt và gradient tím-hồng neon."""
        with tempfile.TemporaryDirectory() as tmp:
            comp = Path(tmp) / "SlopPage.tsx"
            comp.write_text(
                "export function BadCard() {\n"
                "  return (\n"
                '    <div onClick={() => {}} className="bg-gradient-to-r from-purple-600 to-pink-500 transition-all outline-none">\n'
                '      <img src="/banner.png" />\n'
                '      <p className="text-slate-300">Mờ nhạt</p>\n'
                "    </div>\n"
                "  );\n"
                "}\n",
                encoding="utf-8",
            )
            report = ui_audit.scan_ui_tree(Path(tmp))
            self.assertFalse(report["ok"])
            rules = {item["rule"] for item in report["findings"]}
            self.assertIn("NON_SEMANTIC_CLICK", rules)
            self.assertIn("OUTLINE_NONE_NO_FOCUS", rules)
            self.assertIn("IMG_MISSING_ALT", rules)
            self.assertIn("TRANSITION_ALL", rules)
            self.assertIn("AI_SLOP_NEON_GRADIENT", rules)
            self.assertIn("LOW_CONTRAST_TEXT", rules)


if __name__ == "__main__":
    unittest.main()
