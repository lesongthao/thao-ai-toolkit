"""Kiểm tra chất lượng tài liệu kỹ thuật Markdown, cú pháp Mermaid và lỗi văn phong AI.

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python scripts/md_quality_check.py --root <duong_dan_du_an> [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "dist", "build", "out", ".vite",
    ".next", ".nuxt", ".turbo", ".parcel-cache", "coverage", "target", "release",
    "bin", "obj", ".pio", "__pycache__", ".pytest_cache", ".ruff_cache", ".runs",
    ".agent-runs", ".workspace-rollout", ".agents", ".audit", ".upgrade-backups",
    ".sync-backups", "vendor", "artifacts",
}
RULE_META_FILES = {"AGENTS.md", "GEMINI.md", "CLAUDE.md", "SKILL.md"}
META_NEGATION_RE = re.compile(
    r"\b(?:không|cấm|bị cấm|tránh|loại bỏ|khử|mùi ai|rào đón|ví dụ lỗi|sai:|không viết|không dùng|không xuất hiện)\b",
    re.IGNORECASE,
)
INLINE_CODE_OR_QUOTE_RE = re.compile(r"`[^`]+`|\"[^\"]+\"|'[^']+'|“[^”]+”")

SUPPORTED_MERMAID_HEADERS = (
    "flowchart ", "graph ", "sequenceDiagram", "stateDiagram-v2",
    "stateDiagram", "classDiagram", "erDiagram", "xychart-beta",
)

AI_HEDGING_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\btình huống giả định\b", re.IGNORECASE), "Cụm từ rào đón AI 'tình huống giả định'"),
    (re.compile(r"\bý kiến giả định\b", re.IGNORECASE), "Cụm từ rào đón AI 'ý kiến giả định'"),
    (re.compile(r"\bcần người (?:làm|dùng|học) xác nhận\b", re.IGNORECASE), "Cụm từ rào đón AI 'cần người ... xác nhận'"),
    (re.compile(r"\btrong bối cảnh .*? hiện đại ngày nay\b", re.IGNORECASE), "Mở bài sáo rỗng mùi AI"),
    (re.compile(r"\bkhông thể phủ nhận rằng\b", re.IGNORECASE), "Văn phong sáo rỗng 'không thể phủ nhận rằng'"),
)

UNQUOTED_MERMAID_LABEL = re.compile(r"\b[A-Za-z0-9_-]+\[(?!\")[^\n\]\"]*[()\[\]{}][^\n\]\"]*\]")
HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
ALERT_RE = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]")
FENCE_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")


def configure_stdio() -> None:
    """Đảm bảo luồng xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _prose_for_hedging_scan(line: str, filename: str) -> str:
    """Lọc bỏ các trích dẫn trong ngoặc/code-span khi dòng hoặc tệp đang mô tả quy tắc cấm văn mẫu."""
    if filename in RULE_META_FILES or "zero-ai-footprint" in filename.lower():
        return ""
    without_code = re.sub(r"`[^`]+`", " ", line)
    if META_NEGATION_RE.search(without_code):
        return INLINE_CODE_OR_QUOTE_RE.sub(" ", without_code)
    return without_code


def _check_prose_line(
    rel: str, idx: int, line: str, filename: str, last_heading: int, prev_alert: bool
) -> tuple[list[dict[str, Any]], int, bool]:
    """Kiểm tra nhảy cấp tiêu đề, hộp cảnh báo liên tiếp và cụm từ rào đón AI trên một dòng văn bản."""
    issues: list[dict[str, Any]] = []
    stripped = line.strip()
    heading_match = HEADING_RE.match(line)
    if heading_match:
        level = len(heading_match.group(1))
        if last_heading > 0 and level > last_heading + 1:
            issues.append({
                "file": rel, "line": idx, "rule": "HEADING_JUMP", "severity": "P2",
                "message": f"Nhảy cấp tiêu đề từ H{last_heading} xuống H{level} (bỏ qua H{last_heading + 1}).",
            })
        last_heading = level

    if ALERT_RE.match(stripped):
        if prev_alert:
            issues.append({
                "file": rel, "line": idx, "rule": "CONSECUTIVE_ALERTS", "severity": "P2",
                "message": "Hai hộp cảnh báo GitHub [!...] đặt liên tiếp gây rối thị giác; hãy gộp hoặc chèn đoạn dẫn.",
            })
        prev_alert = True
    elif stripped and not stripped.startswith(">"):
        prev_alert = False

    scannable = _prose_for_hedging_scan(line, filename)
    if scannable:
        for pattern, desc in AI_HEDGING_PATTERNS:
            if pattern.search(scannable):
                issues.append({
                    "file": rel, "line": idx, "rule": "AI_FOOTPRINT", "severity": "P1",
                    "message": f"Phát hiện {desc}; hãy viết khẳng định trực diện bằng số liệu thực.",
                })
    return issues, last_heading, prev_alert


def check_markdown_file(path: Path, root: Path) -> list[dict[str, Any]]:
    """Phân tích một tệp Markdown để tìm lỗi cấu trúc, cú pháp Mermaid và cụm từ rào đón AI."""
    rel = path.relative_to(root).as_posix() if path != root else path.name
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    findings: list[dict[str, Any]] = []
    in_fence, fence_marker, fence_lang, fence_start = False, "", "", 0
    mermaid_lines: list[tuple[int, str]] = []
    last_heading, prev_alert = 0, False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        fence_match = FENCE_RE.match(stripped)
        if not in_fence and fence_match:
            fence_marker = fence_match.group(1)
            info = fence_match.group(2).strip()
            fence_lang = info.split()[0].lower() if info else ""
            in_fence, fence_start, mermaid_lines, prev_alert = True, idx, [], False
            if not fence_lang:
                findings.append({
                    "file": rel, "line": idx, "rule": "UNLABELED_FENCE", "severity": "P2",
                    "message": "Khối mã thiếu nhãn ngôn ngữ (ví dụ: ```python, ```powershell, ```text).",
                })
            continue
        if in_fence:
            if stripped == fence_marker:
                if fence_lang == "mermaid":
                    findings.extend(_validate_mermaid_block(rel, fence_start, mermaid_lines))
                in_fence, fence_marker, fence_lang = False, "", ""
            elif fence_lang == "mermaid":
                mermaid_lines.append((idx, line))
            continue

        line_issues, last_heading, prev_alert = _check_prose_line(rel, idx, line, path.name, last_heading, prev_alert)
        findings.extend(line_issues)

    if in_fence:
        findings.append({
            "file": rel, "line": fence_start, "rule": "UNCLOSED_FENCE", "severity": "P0",
            "message": f"Khối mã mở tại dòng {fence_start} chưa được đóng bằng {fence_marker}.",
        })
    return findings


def _validate_mermaid_block(rel: str, start_line: int, mermaid_lines: list[tuple[int, str]]) -> list[dict[str, Any]]:
    """Kiểm tra cú pháp an toàn cho khối sơ đồ Mermaid."""
    issues: list[dict[str, Any]] = []
    content_lines = [(ln, txt.strip()) for ln, txt in mermaid_lines if txt.strip() and not txt.strip().startswith("%%")]
    if not content_lines:
        issues.append({"file": rel, "line": start_line, "rule": "MERMAID_EMPTY", "severity": "P1", "message": "Khối sơ đồ Mermaid rỗng."})
        return issues

    first_ln, first_stmt = content_lines[0]
    if not any(first_stmt.startswith(hdr) for hdr in SUPPORTED_MERMAID_HEADERS):
        issues.append({
            "file": rel, "line": first_ln, "rule": "MERMAID_UNSUPPORTED_TYPE", "severity": "P1",
            "message": f"Loại biểu đồ Mermaid '{first_stmt.split()[0]}' dễ lỗi tương thích; ưu tiên flowchart, sequenceDiagram, stateDiagram-v2, classDiagram, erDiagram.",
        })

    for ln, raw_line in mermaid_lines:
        if UNQUOTED_MERMAID_LABEL.search(raw_line):
            issues.append({
                "file": rel, "line": ln, "rule": "MERMAID_UNQUOTED_SPECIAL", "severity": "P0",
                "message": "Nhãn nút Mermaid chứa dấu ngoặc nhưng chưa bọc trong ngoặc kép (ví dụ: dùng id[\"Nhãn (v2)\"] thay vì id[Nhãn (v2)]).",
            })
    return issues


def _discover_md_files(target: Path) -> list[Path]:
    """Liệt kê tệp `.md` tôn trọng `.gitignore` và cắt nhánh thư mục ngoài phạm vi."""
    if (target / ".git").exists():
        try:
            proc = subprocess.run(
                ["git", "-C", str(target), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                capture_output=True, timeout=5, check=False,
            )
            if proc.returncode == 0:
                items: list[Path] = []
                for raw in proc.stdout.split(b"\x00"):
                    if not raw:
                        continue
                    rel = raw.decode("utf-8", errors="replace").replace("\\", "/")
                    parts = tuple(p for p in rel.split("/") if p and p != ".")
                    if any(part in SKIP_DIRS for part in parts):
                        continue
                    fp = target / Path(*parts)
                    if fp.suffix.lower() == ".md" and fp.is_file() and not fp.is_symlink():
                        items.append(fp)
                return sorted(items)
        except (OSError, subprocess.TimeoutExpired):
            pass

    files: list[Path] = []
    for dirpath, dirs, filenames in os.walk(target, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not Path(dirpath, d).is_symlink())
        base = Path(dirpath)
        for fname in sorted(filenames):
            fp = base / fname
            if fp.suffix.lower() == ".md" and fp.is_file() and not fp.is_symlink():
                files.append(fp)
    return files


def scan_markdown_tree(target: Path, files: list[Path] | None = None) -> dict[str, Any]:
    """Quét một tệp, danh sách tệp hoặc toàn bộ cây thư mục để kiểm định tài liệu Markdown."""
    target = target.resolve()
    if target.is_file():
        md_files, base = [target], target.parent
    else:
        base = target
        md_files = [p for p in files if p.suffix.lower() == ".md"] if files is not None else _discover_md_files(target)

    all_findings: list[dict[str, Any]] = []
    for md_file in md_files:
        all_findings.extend(check_markdown_file(md_file, base))
    return {"ok": len(all_findings) == 0, "scanned_files": len(md_files), "findings": all_findings}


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
