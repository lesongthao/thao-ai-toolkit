"""Bản đồ ký hiệu AST xếp hạng PageRank (`map`), mục lục tệp lớn (`outline`), Radar không gian mẹ & trích hàm."""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any

try:
    from .common import configure_output, inside, reject_symlinks
    from .git_files import discover_subrepos, list_project_files
    from .repo_graph import (
        CODE_EXTS, MAX_FILE_BYTES, analyze_file, compute_centrality,
        is_sensitive, parse_generic, score_file,
    )
    from .workspace_hub import build_workspace_radar
except ImportError:
    from common import configure_output, inside, reject_symlinks
    from git_files import discover_subrepos, list_project_files
    from repo_graph import (
        CODE_EXTS, MAX_FILE_BYTES, analyze_file, compute_centrality,
        is_sensitive, parse_generic, score_file,
    )
    from workspace_hub import build_workspace_radar


def _umbrella_repo_map(root: Path) -> dict[str, Any]:
    """Trả bản đồ Radar các dự án con khi đứng ở thư mục mẹ đa kho Git (tránh quét tràn 20+ dự án)."""
    radar = build_workspace_radar(root)
    txt = radar["radar_text"]
    return {
        "ok": True,
        "mode": "umbrella",
        "root": str(root),
        "files_scanned": radar["project_count"],
        "files_shown": radar["project_count"],
        "raw_chars": len(txt),
        "map_chars": len(txt),
        "est_tokens": max(1, len(txt) // 4),
        "saved_pct": 0.0,
        "projects": radar["projects"],
        "map_text": txt,
    }


def _render_map_blocks(ranked: list[tuple[float, str, int, list[dict[str, Any]]]], focus_terms: list[str], max_chars: int, max_files: int) -> tuple[str, int]:
    """Định dạng danh sách ký hiệu đã xếp hạng PageRank vừa khít ngân sách ký tự mục tiêu."""
    per_file_cap = 20 if focus_terms or len(ranked) <= 12 else (10 if len(ranked) <= 35 else 7)
    blocks: list[str] = []
    used, shown = 0, 0
    for _, rel, line_cnt, syms in ranked[:max_files]:
        lines = [f"## {rel} ({line_cnt}L)"]
        for s in syms[:per_file_cap]:
            span = f"L{s['start']}-{s['end']}" if s["end"] > s["start"] else f"L{s['start']}"
            lines.append(f"  - {span}: {s['sig']}")
        if len(syms) > per_file_cap:
            lines.append(f"  - ... (+{len(syms) - per_file_cap} ký hiệu nữa; dùng `outline` xem trọn tệp)")
        block = "\n".join(lines)
        if used + len(block) + 2 > max_chars and blocks:
            break
        blocks.append(block)
        used += len(block) + 2
        shown += 1
    return ("\n\n".join(blocks) if blocks else "(Không tìm thấy tệp mã nguồn phù hợp)"), shown


def build_repo_map(
    root_dir: str | Path,
    focus: str = "",
    max_chars: int = 12000,
    max_files: int = 80,
) -> dict[str, Any]:
    """Sinh bản đồ ký hiệu AST xếp hạng PageRank (hoặc Radar đa dự án nếu là không gian mẹ)."""
    root = Path(root_dir).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Thư mục dự án không tồn tại: {root}")
    if not (root / ".git").exists() and len(discover_subrepos(root)) >= 2:
        return _umbrella_repo_map(root)

    focus_terms = [t.lower() for t in re.findall(r"[\w.-]+", focus) if len(t) >= 2]
    file_records: list[tuple[str, int, list[dict[str, Any]]]] = []
    imports_map: dict[str, list[str]] = {}
    raw_chars = 0
    for fp in list_project_files(root):
        if fp.suffix.lower() not in CODE_EXTS or is_sensitive(fp):
            continue
        try:
            if fp.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        rel = fp.relative_to(root).as_posix()
        chars, line_cnt, imps, syms = analyze_file(fp)
        raw_chars += chars
        imports_map[rel] = imps
        file_records.append((rel, line_cnt, syms))

    centrality = compute_centrality([r for r, _, _ in file_records], imports_map)
    ranked = sorted(
        ((score_file(rel, focus_terms, syms, centrality.get(rel, 1.0)), rel, lc, syms) for rel, lc, syms in file_records),
        key=lambda x: (-x[0], x[1]),
    )
    map_text, shown = _render_map_blocks(ranked, focus_terms, max_chars, max_files)
    saved = round((1 - len(map_text) / max(raw_chars, 1)) * 100, 1) if raw_chars else 0.0
    return {
        "ok": True, "root": str(root), "files_scanned": len(ranked), "files_shown": shown,
        "raw_chars": raw_chars, "map_chars": len(map_text), "est_tokens": max(1, len(map_text) // 4),
        "saved_pct": max(0.0, saved), "map_text": map_text,
    }


def outline_file(root_dir: str | Path, rel_path: str) -> dict[str, Any]:
    """Liệt kê toàn bộ class/method/hàm kèm dòng và tóm tắt docstring của 1 tệp lớn trước khi đọc chi tiết."""
    root = Path(root_dir).expanduser().resolve()
    target = (root / rel_path).resolve()
    reject_symlinks(target)
    if not inside(target, root) or not target.is_file() or is_sensitive(target):
        raise ValueError(f"Đường dẫn tệp không hợp lệ hoặc bị từ chối: {rel_path}")
    _, line_cnt, _, syms = analyze_file(target)
    syms_sorted = sorted(syms, key=lambda s: int(s["start"]))
    lines = [f"# Outline: {rel_path} ({line_cnt}L, {len(syms_sorted)} ký hiệu)"]
    for s in syms_sorted:
        span = f"L{s['start']}-{s['end']}" if s["end"] > s["start"] else f"L{s['start']}"
        lines.append(f"- {span}: {s['sig']}{s['doc']}")
    return {"ok": True, "file": rel_path, "lines": line_cnt, "symbol_count": len(syms_sorted), "outline": "\n".join(lines)}


def extract_symbol(root_dir: str | Path, rel_path: str, symbol_name: str) -> dict[str, Any]:
    """Đọc chính xác mã nguồn của 1 class/hàm cụ thể thay vì tải cả tệp dài."""
    root = Path(root_dir).expanduser().resolve()
    target = (root / rel_path).resolve()
    reject_symlinks(target)
    if not inside(target, root) or not target.is_file() or is_sensitive(target):
        raise ValueError(f"Đường dẫn tệp không hợp lệ hoặc bị từ chối: {rel_path}")
    text = target.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    start_ln, end_ln = _locate_symbol_span(text, lines, target.suffix.lower(), symbol_name)
    if not start_ln:
        raise ValueError(f"Không tìm thấy `{symbol_name}` trong `{rel_path}`.")
    snippet = "\n".join(f"{n:4d}: {lines[n - 1]}" for n in range(start_ln, min(end_ln, len(lines)) + 1))
    return {"ok": True, "file": rel_path, "symbol": symbol_name, "start": start_ln, "end": end_ln, "code": snippet}


def _locate_symbol_span(text: str, lines: list[str], suffix: str, symbol_name: str) -> tuple[int, int]:
    """Xác định cặp dòng `(bắt_đầu, kết_thúc)` của ký hiệu trong tệp Python hoặc TS/JS/C++."""
    if suffix == ".py":
        tree = ast.parse(text)
        parts = symbol_name.split(".")
        for node in ast.walk(tree):
            if len(parts) == 2 and isinstance(node, ast.ClassDef) and node.name == parts[0]:
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == parts[1]:
                        return child.lineno, getattr(child, "end_lineno", child.lineno) or child.lineno
            elif len(parts) == 1 and isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol_name:
                return node.lineno, getattr(node, "end_lineno", node.lineno) or node.lineno
        return 0, 0

    for s in parse_generic(text, suffix)[1]:
        if s["name"] == symbol_name:
            start_ln = int(s["start"])
            depth, seen, end_ln = 0, False, 0
            for idx in range(start_ln - 1, len(lines)):
                depth += lines[idx].count("{") - lines[idx].count("}")
                seen = seen or ("{" in lines[idx])
                if seen and depth <= 0:
                    end_ln = idx + 1
                    break
            return start_ln, end_ln or min(len(lines), start_ln + 60)
    return 0, 0


def pack_files(root_dir: str | Path, rel_paths: list[str], max_chars: int = 24000) -> dict[str, Any]:
    """Đóng gói danh sách tệp chỉ định (an toàn, bỏ tệp bí mật) kèm ước lượng token."""
    root = Path(root_dir).expanduser().resolve()
    chunks: list[str] = []
    used = 0
    for rel in rel_paths:
        target = (root / rel).resolve()
        if target.is_symlink() or not inside(target, root) or not target.is_file() or is_sensitive(target):
            continue
        body = target.read_text(encoding="utf-8-sig", errors="replace")
        sec = f"=== FILE: {rel} ===\n{body.rstrip()}\n"
        if used + len(sec) > max_chars and chunks:
            break
        chunks.append(sec)
        used += len(sec)
    packed = "\n".join(chunks)
    return {"ok": True, "packed_chars": len(packed), "est_tokens": max(1, len(packed) // 4), "content": packed}


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh tạo Repo-Map PageRank, Outline tệp lớn và đọc ký hiệu chọn lọc."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="cmd", required=True)
    pm = sub.add_parser("map", help="Tạo bản đồ AST xếp hạng PageRank toàn dự án")
    pm.add_argument("--root", default=".")
    pm.add_argument("--focus", default="")
    pm.add_argument("--max-chars", type=int, default=12000)
    po = sub.add_parser("outline", help="Xem toàn bộ mục lục hàm/class kèm docstring của 1 tệp")
    po.add_argument("--root", default=".")
    po.add_argument("--file", required=True)
    ps = sub.add_parser("symbol", help="Đọc đúng 1 class/hàm theo tên")
    ps.add_argument("--root", default=".")
    ps.add_argument("--file", required=True)
    ps.add_argument("--name", required=True)
    pp = sub.add_parser("pack", help="Gom danh sách tệp chọn lọc")
    pp.add_argument("--root", default=".")
    pp.add_argument("--files", nargs="+", required=True)
    pp.add_argument("--max-chars", type=int, default=24000)

    args = parser.parse_args(argv)
    if args.cmd == "map":
        res = build_repo_map(args.root, focus=args.focus, max_chars=args.max_chars)
        out_txt = f"# Repo-Map ({res['files_shown']}/{res['files_scanned']} tệp, tiết kiệm {res['saved_pct']}%)\n\n{res['map_text']}"
    elif args.cmd == "outline":
        res = outline_file(args.root, args.file)
        out_txt = res["outline"]
    elif args.cmd == "symbol":
        res = extract_symbol(args.root, args.file, args.name)
        out_txt = res["code"]
    else:
        res = pack_files(args.root, args.files, max_chars=args.max_chars)
        out_txt = res["content"]
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else out_txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
