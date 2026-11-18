"""Kiểm tra chất lượng tài liệu kỹ thuật Markdown, cú pháp Mermaid và lỗi văn phong AI.

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python scripts/md_quality_check.py --root <duong_dan_du_an> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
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

SUPPORTED_MERMAID_HEADERS = (
    "flowchart ",
    "graph ",
    "sequenceDiagram",
    "stateDiagram-v2",
    "stateDiagram",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)

AI_HEDGING_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\btình huống giả định\b", re.IGNORECASE), "Cụm từ rào đón AI 'tình huống giả định'"),
    (re.compile(r"\bý kiến giả định\b", re.IGNORECASE), "Cụm từ rào đón AI 'ý kiến giả định'"),
    (re.compile(r"\bcần người (?:làm|dùng|học) xác nhận\b", re.IGNORECASE), "Cụm từ rào đón AI 'cần người ... xác nhận'"),
    (re.compile(r"\btrong bối cảnh .*? hiện đại ngày nay\b", re.IGNORECASE), "Mở bài sáo rỗng mùi AI"),
    (re.compile(r"\bkhông thể phủ nhận rằng\b", re.IGNORECASE), "Văn phong sáo rỗng 'không thể phủ nhận rằng'"),
)

# Bắt nhãn Mermaid dạng id[Text (info)] quên bọc dấu ngoặc kép id["Text (info)"]
UNQUOTED_MERMAID_LABEL = re.compile(r"\b[A-Za-z0-9_-]+\[(?!\")[^\n\]\"]*[()\[\]{}][^\n\]\"]*\]")
HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
ALERT_RE = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]")
FENCE_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")


def configure_stdio() -> None:
    """Đảm bảo luồng xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def check_markdown_file(path: Path, root: Path) -> list[dict[str, Any]]:
    """Phân tích một tệp Markdown để tìm lỗi cấu trúc, cú pháp Mermaid và cụm từ rào đón AI.

    Args:
        path: Đường dẫn tuyệt đối tới tệp Markdown.
        root: Thư mục gốc để hiển thị đường dẫn tương đối gọn gàng.

    Returns:
        Danh sách các phát hiện lỗi kèm mã dòng và mức độ nghiêm trọng.
    """
    rel = path.relative_to(root).as_posix() if path != root else path.name
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    findings: list[dict[str, Any]] = []

    in_fence = False
    fence_marker = ""
    fence_lang = ""
    fence_start_line = 0
    mermaid_lines: list[tuple[int, str]] = []
    last_heading_level = 0
    prev_was_alert_block = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        fence_match = FENCE_RE.match(stripped)

        if not in_fence and fence_match:
            marker, info = fence_match.group(1), fence_match.group(2).strip()
            in_fence = True
            fence_marker = marker
            fence_lang = info.split()[0].lower() if info else ""
            fence_start_line = idx
            mermaid_lines = []
            if not fence_lang:
                findings.append({
                    "file": rel,
                    "line": idx,
                    "rule": "UNLABELED_FENCE",
                    "severity": "P2",
                    "message": "Khối mã thiếu nhãn ngôn ngữ (ví dụ: ```python, ```powershell, ```text).",
                })
            prev_was_alert_block = False
            continue

        if in_fence:
            if stripped.startswith(fence_marker) and stripped == fence_marker:
                if fence_lang == "mermaid":
                    findings.extend(_validate_mermaid_block(rel, fence_start_line, mermaid_lines))
                in_fence = False
                fence_marker = ""
                fence_lang = ""
            elif fence_lang == "mermaid":
                mermaid_lines.append((idx, line))
            continue

        # 1. Kiểm tra nhảy cấp tiêu đề (ví dụ H1 -> H3)
        heading_match = HEADING_RE.match(line)
        if heading_match:
            level = len(heading_match.group(1))
            if last_heading_level > 0 and level > last_heading_level + 1:
                findings.append({
                    "file": rel,
                    "line": idx,
                    "rule": "HEADING_JUMP",
                    "severity": "P2",
                    "message": f"Nhảy cấp tiêu đề từ H{last_heading_level} xuống H{level} (bỏ qua H{last_heading_level + 1}).",
                })
            last_heading_level = level

        # 2. Kiểm tra hai hộp cảnh báo GFM đặt sát nhau không có dòng văn bản ngăn cách
        if ALERT_RE.match(stripped):
            if prev_was_alert_block:
                findings.append({
                    "file": rel,
                    "line": idx,
                    "rule": "CONSECUTIVE_ALERTS",
                    "severity": "P2",
                    "message": "Hai hộp cảnh báo GitHub [!...] đặt liên tiếp gây rối thị giác; hãy gộp hoặc chèn đoạn dẫn.",
                })
            prev_was_alert_block = True
        elif stripped and not stripped.startswith(">"):
            prev_was_alert_block = False

        # 3. Quét cụm từ rào đón / sáo rỗng mùi AI ngoài khối mã
        for pattern, desc in AI_HEDGING_PATTERNS:
            if pattern.search(line):
                findings.append({
                    "file": rel,
                    "line": idx,
                    "rule": "AI_FOOTPRINT",
                    "severity": "P1",
                    "message": f"Phát hiện {desc}; hãy viết khẳng định trực diện bằng số liệu thực.",
                })

    if in_fence:
        findings.append({
            "file": rel,
            "line": fence_start_line,
            "rule": "UNCLOSED_FENCE",
            "severity": "P0",
            "message": f"Khối mã mở tại dòng {fence_start_line} chưa được đóng bằng {fence_marker}.",
        })

    return findings


def _validate_mermaid_block(
    rel: str, start_line: int, mermaid_lines: list[tuple[int, str]]
) -> list[dict[str, Any]]:
    """Kiểm tra cú pháp an toàn cho khối sơ đồ Mermaid."""
    issues: list[dict[str, Any]] = []
    content_lines = [(ln, txt.strip()) for ln, txt in mermaid_lines if txt.strip() and not txt.strip().startswith("%%")]
    if not content_lines:
        issues.append({
            "file": rel,
            "line": start_line,
            "rule": "MERMAID_EMPTY",
            "severity": "P1",
            "message": "Khối sơ đồ Mermaid rỗng.",
        })
        return issues

    first_ln, first_stmt = content_lines[0]
    if not any(first_stmt.startswith(hdr) for hdr in SUPPORTED_MERMAID_HEADERS):
        issues.append({
            "file": rel,
            "line": first_ln,
            "rule": "MERMAID_UNSUPPORTED_TYPE",
            "severity": "P1",
            "message": f"Loại biểu đồ Mermaid '{first_stmt.split()[0]}' dễ lỗi tương thích; ưu tiên flowchart, sequenceDiagram, stateDiagram-v2, classDiagram, erDiagram.",
        })

    for ln, raw_line in mermaid_lines:
        if UNQUOTED_MERMAID_LABEL.search(raw_line):
            issues.append({
                "file": rel,
                "line": ln,
                "rule": "MERMAID_UNQUOTED_SPECIAL",
                "severity": "P0",
                "message": "Nhãn nút Mermaid chứa dấu ngoặc nhưng chưa bọc trong ngoặc kép (ví dụ: dùng id[\"Nhãn (v2)\"] thay vì id[Nhãn (v2)]).",
            })
    return issues


def scan_markdown_tree(target: Path) -> dict[str, Any]:
    """Quét một tệp hoặc toàn bộ cây thư mục để kiểm định tài liệu Markdown."""
    target = target.resolve()
    files: list[Path] = []
    if target.is_file():
        files = [target]
        base = target.parent
    else:
        base = target
        for p in sorted(target.rglob("*.md")):
            if any(part in SKIP_DIRS for part in p.relative_to(target).parts):
                continue
            files.append(p)

    all_findings: list[dict[str, Any]] = []
    for md_file in files:
        all_findings.extend(check_markdown_file(md_file, base))

    return {
        "ok": len(all_findings) == 0,
        "scanned_files": len(files),
        "findings": all_findings,
    }


def main() -> int:
    """Điểm vào dòng lệnh cho công cụ kiểm định chất lượng Markdown."""
    configure_stdio()
    parser = argparse.ArgumentParser(description="Kiểm tra chất lượng tài liệu kỹ thuật Markdown & Mermaid.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc hoặc tệp .md cần quét.")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả định dạng JSON.")
    args = parser.parse_args()

    report = scan_markdown_tree(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif report["ok"]:
        print(f"Markdown Audit ĐẠT: đã quét {report['scanned_files']} tệp tại {args.root.resolve()}")
    else:
        print(f"Markdown Audit PHÁT HIỆN {len(report['findings'])} VẤN ĐỀ:")
        for item in report["findings"]:
            print(f"  {item['file']}:{item['line']} - [{item['severity']}/{item['rule']}] {item['message']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
