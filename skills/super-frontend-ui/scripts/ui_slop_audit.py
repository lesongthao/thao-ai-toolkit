"""Kiểm toán tự động mã nguồn giao diện (Accessibility, Hiệu năng CSS/DOM & Dấu hiệu AI Slop).

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python scripts/ui_slop_audit.py --root <duong_dan_du_an> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

UI_EXTENSIONS = {".tsx", ".jsx", ".html", ".vue", ".svelte", ".css"}
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".next",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".runs",
    ".agent-runs",
    ".workspace-rollout",
    ".agents",
    ".audit",
    ".upgrade-backups",
    ".sync-backups",
}

# Danh sách quy tắc kiểm toán phân loại mức độ nghiêm trọng P0 (Chặn) -> P3 (Tinh chỉnh)
LINE_RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    (
        "P0",
        "NON_SEMANTIC_CLICK",
        re.compile(r"<(?:div|span)\b[^>]*\bonClick\s*=", re.IGNORECASE),
        "Dùng <div>/<span> gắn onClick gây mất hỗ trợ bàn phím; hãy đổi sang <button type=\"button\"> hoặc <a>.",
    ),
    (
        "P0",
        "ZOOM_DISABLED",
        re.compile(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b", re.IGNORECASE),
        "Cấm khóa phóng đại màn hình (user-scalable=no / maximum-scale=1); vi phạm khả năng tiếp cận WCAG.",
    ),
    (
        "P1",
        "OUTLINE_NONE_NO_FOCUS",
        re.compile(r"\boutline-none\b|outline\s*:\s*none", re.IGNORECASE),
        "Xóa viền tiêu điểm (outline-none) mà thiếu focus-visible:ring-* làm người dùng bàn phím mất dấu vị trí.",
    ),
    (
        "P1",
        "IMG_MISSING_ALT",
        re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.IGNORECASE),
        "Thẻ <img> thiếu thuộc tính alt (dùng alt=\"\" nếu là ảnh trang trí thuần túy).",
    ),
    (
        "P2",
        "TRANSITION_ALL",
        re.compile(r"\btransition-all\b|transition\s*:\s*all\b", re.IGNORECASE),
        "Tránh 'transition-all' gây giật bố cục; chỉ định rõ transition-colors, transition-opacity hoặc transition-transform.",
    ),
    (
        "P2",
        "LOW_CONTRAST_TEXT",
        re.compile(r"\btext-(?:slate|gray|zinc)-300\b"),
        "Chữ xám nhạt (text-slate-300/gray-300) dễ mù chữ trên nền sáng; ưu tiên text-slate-600/700 trở lên.",
    ),
    (
        "P2",
        "AI_SLOP_NEON_GRADIENT",
        re.compile(r"from-(?:purple|fuchsia|violet)-\d+[^\"'\n]*to-(?:pink|purple|indigo)-\d+"),
        "Dải màu tím-hồng neon đặc trưng 'AI Slop'; ưu tiên bảng màu trung tính Slate kết hợp nhấn Tech Blue / Emerald.",
    ),
    (
        "P3",
        "PASTE_BLOCKED",
        re.compile(r"onPaste\s*=\s*\{[^}]*preventDefault", re.IGNORECASE),
        "Không chặn thao tác dán (onPaste preventDefault) trên ô nhập liệu của người dùng.",
    ),
)

FOCUS_REPLACEMENT_RE = re.compile(r"focus-visible:|focus:ring", re.IGNORECASE)


def configure_stdio() -> None:
    """Đảm bảo luồng xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def audit_ui_file(path: Path, root: Path) -> list[dict[str, Any]]:
    """Quét một tệp giao diện để phát hiện lỗi Accessibility, Hiệu năng và AI Slop.

    Args:
        path: Đường dẫn tệp giao diện cần kiểm tra.
        root: Thư mục gốc để tính đường dẫn tương đối.

    Returns:
        Danh sách phát hiện kèm tọa độ dòng và mức độ P0–P3.
    """
    rel = path.relative_to(root).as_posix() if path != root else path.name
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    findings: list[dict[str, Any]] = []

    for idx, line in enumerate(lines, start=1):
        for severity, code, pattern, message in LINE_RULES:
            if not pattern.search(line):
                continue
            if code == "OUTLINE_NONE_NO_FOCUS" and FOCUS_REPLACEMENT_RE.search(line):
                continue
            findings.append({
                "file": rel,
                "line": idx,
                "severity": severity,
                "rule": code,
                "message": message,
            })
    return findings


def scan_ui_tree(target: Path) -> dict[str, Any]:
    """Quét toàn bộ tệp giao diện trong thư mục mục tiêu."""
    target = target.resolve()
    files: list[Path] = []
    if target.is_file():
        files = [target]
        base = target.parent
    else:
        base = target
        for p in sorted(target.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in UI_EXTENSIONS:
                continue
            if any(part in SKIP_DIRS for part in p.relative_to(target).parts):
                continue
            files.append(p)

    findings: list[dict[str, Any]] = []
    for f in files:
        findings.extend(audit_ui_file(f, base))

    blocking = sum(1 for item in findings if item["severity"] in {"P0", "P1"})
    return {
        "ok": blocking == 0 and len(findings) == 0,
        "blocking_count": blocking,
        "scanned_files": len(files),
        "findings": findings,
    }


def main() -> int:
    """Điểm vào dòng lệnh cho công cụ kiểm toán giao diện."""
    configure_stdio()
    parser = argparse.ArgumentParser(description="Kiểm toán giao diện Web/App chuẩn Vercel & Anti-Slop.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục dự án hoặc tệp UI cần kiểm tra.")
    parser.add_argument("--json", action="store_true", help="Xuất báo cáo dạng JSON.")
    args = parser.parse_args()

    report = scan_ui_tree(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif report["ok"]:
        print(f"UI Audit ĐẠT: đã quét {report['scanned_files']} tệp giao diện tại {args.root.resolve()}")
    else:
        print(f"UI Audit PHÁT HIỆN {len(report['findings'])} VẤN ĐỀ (P0/P1 nghiêm trọng: {report['blocking_count']}):")
        for item in report["findings"]:
            print(f"  {item['file']}:{item['line']} - [{item['severity']}/{item['rule']}] {item['message']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
