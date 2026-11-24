"""Tạo bản đồ ký hiệu AST (Repo-Map) và trích xuất hàm chọn lọc để giảm 70-90% token đọc mã."""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any

try:
    from .common import configure_output, inside, reject_symlinks
except ImportError:
    from common import configure_output, inside, reject_symlinks

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "dist", "build", ".next",
    "__pycache__", ".pytest_cache", ".ruff_cache", ".agents", ".runs",
    ".audit", ".upgrade-backups", ".sync-backups",
}
CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".c", ".cpp", ".cc", ".h", ".hpp", ".ino", ".go", ".rs",
}
MAX_FILE_BYTES = 256 * 1024
TS_SYM_RE = re.compile(
    r"^(?:export\s+(?:default\s+)?)?(?:async\s+)?(function|class|interface|type|const)\s+"
    r"([A-Za-z_]\w*)\s*(\([^\n{;]{0,90}\)|=\s*(?:async\s*)?\([^\n{;]{0,90}\)\s*=>)?"
)
C_SYM_RE = re.compile(
    r"^(?:(?:static|inline|virtual|extern|constexpr)\s+)*"
    r"(class|struct|enum|[A-Za-z_][\w:*&<>\s]{1,40})\s+([A-Za-z_]\w*)\s*(\([^\n;{}]{0,80}\))?\s*\{"
)


def _is_sensitive(path: Path) -> bool:
    """Chặn đọc các tệp chứa bí mật môi trường hoặc khóa riêng tư."""
    low = path.name.lower()
    return low.startswith(".env") or low == "auth.json" or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}


def _iter_code_files(root: Path) -> list[Path]:
    """Liệt kê tệp mã nguồn hợp lệ bên trong dự án (bỏ thư mục build và bí mật)."""
    resolved = root.resolve()
    files: list[Path] = []
    for path in sorted(resolved.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in CODE_EXTS:
            continue
        if _is_sensitive(path):
            continue
        rel_parts = path.relative_to(resolved).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        try:
            if path.stat().st_size <= MAX_FILE_BYTES:
                files.append(path)
        except OSError:
            continue
    return files


def _py_sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Tạo chuỗi chữ ký gọn gồm tham số và kiểu trả về cho hàm Python."""
    args = [a.arg for a in node.args.posonlyargs] + [a.arg for a in node.args.args]
    if node.args.kwonlyargs:
        args.extend(a.arg for a in node.args.kwonlyargs)
    ret = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
    return f"{prefix}{node.name}({', '.join(args[:6])}{', ...' if len(args) > 6 else ''}){ret}"


def _extract_python_symbols(text: str) -> list[dict[str, Any]]:
    """Dùng `ast.parse` lấy danh sách class và hàm kèm khoảng dòng, bỏ qua thân hàm."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    items: list[dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
            methods = [
                f"{m.name}()" for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
            m_note = f" [{', '.join(methods[:8])}{', ...' if len(methods) > 8 else ''}]" if methods else ""
            items.append({"name": node.name, "sig": f"class {node.name}{m_note}", "start": node.lineno, "end": end_ln})
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
            items.append({"name": node.name, "sig": _py_sig(node), "start": node.lineno, "end": end_ln})
    return items


def _extract_generic_symbols(text: str, ext: str) -> list[dict[str, Any]]:
    """Trích khai báo chính cho JS/TS và C/C++/Arduino bằng biểu thức chính quy nhẹ."""
    items: list[dict[str, Any]] = []
    pattern = TS_SYM_RE if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs"} else C_SYM_RE
    for idx, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith(("//", "/*", "*", "if ", "for ", "while ", "switch ")):
            continue
        m = pattern.match(stripped)
        if not m:
            continue
        kind_tok, name = m.group(1).strip(), m.group(2).strip()
        sig_args = (m.group(3) or "").strip()
        if kind_tok == "const" and not sig_args:
            continue
        items.append({"name": name, "sig": f"{kind_tok} {name}{sig_args}", "start": idx, "end": idx})
    return items


def _file_symbols(path: Path) -> tuple[int, list[dict[str, Any]]]:
    """Đọc tệp nguồn an toàn và trả `(độ dài ký tự thô, danh sách ký hiệu)`."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if path.suffix == ".py":
        syms = _extract_python_symbols(text)
    else:
        syms = _extract_generic_symbols(text, path.suffix.lower())
    return len(text), syms


def _score_file(rel: str, focus_terms: list[str], sym_count: int) -> float:
    """Chấm điểm ưu tiên đường dẫn theo từ khóa tìm kiếm và tệp đầu vào chính."""
    low = rel.lower()
    score = min(sym_count, 20) * 0.4
    if any(tok in low for tok in ("main.", "app.", "server.", "index.", "cli.", "api.", "core")):
        score += 3.0
    for term in focus_terms:
        if term in low:
            score += 12.0
    if ("test" in low or low.startswith("tests/")) and not any("test" in t for t in focus_terms):
        score -= 2.5
    return score


def build_repo_map(
    root_dir: str | Path,
    focus: str = "",
    max_chars: int = 12000,
    max_files: int = 80,
) -> dict[str, Any]:
    """Sinh bản đồ ký hiệu AST toàn kho mã để AI nắm cấu trúc chỉ tốn ~10-25% token gốc."""
    root = Path(root_dir).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Thư mục dự án không tồn tại: {root}")
    focus_terms = [t.lower() for t in re.findall(r"[\w.-]+", focus) if len(t) >= 2]
    entries: list[tuple[float, str, int, list[dict[str, Any]]]] = []
    raw_chars = 0
    for fp in _iter_code_files(root):
        rel = fp.relative_to(root).as_posix()
        size_chars, syms = _file_symbols(fp)
        raw_chars += size_chars
        sc = _score_file(rel, focus_terms, len(syms))
        if focus_terms:
            hit_syms = sum(1 for s in syms if any(t in s["sig"].lower() for t in focus_terms))
            sc += hit_syms * 4.0
        entries.append((sc, rel, len(fp.read_text(encoding="utf-8-sig", errors="replace").splitlines()), syms))

    entries.sort(key=lambda x: (-x[0], x[1]))
    blocks: list[str] = []
    used = 0
    shown = 0
    for _, rel, line_cnt, syms in entries[:max_files]:
        head = f"## {rel} ({line_cnt}L)"
        lines = [head]
        for s in syms[:30]:
            span = f"L{s['start']}-{s['end']}" if s["end"] > s["start"] else f"L{s['start']}"
            lines.append(f"  - {span}: {s['sig']}")
        if len(syms) > 30:
            lines.append(f"  - ... (+{len(syms) - 30} mục nữa)")
        block = "\n".join(lines)
        if used + len(block) + 2 > max_chars and blocks:
            break
        blocks.append(block)
        used += len(block) + 2
        shown += 1

    map_text = "\n\n".join(blocks) if blocks else "(Không tìm thấy tệp mã nguồn phù hợp)"
    saved = round((1 - len(map_text) / max(raw_chars, 1)) * 100, 1) if raw_chars else 0.0
    return {
        "ok": True,
        "root": str(root),
        "files_scanned": len(entries),
        "files_shown": shown,
        "raw_chars": raw_chars,
        "map_chars": len(map_text),
        "est_tokens": max(1, len(map_text) // 4),
        "saved_pct": max(0.0, saved),
        "map_text": map_text,
    }


def extract_symbol(root_dir: str | Path, rel_path: str, symbol_name: str) -> dict[str, Any]:
    """Đọc chính xác mã nguồn của 1 class/hàm cụ thể thay vì tải cả tệp dài."""
    root = Path(root_dir).expanduser().resolve()
    target = (root / rel_path).resolve()
    reject_symlinks(target)
    if not inside(target, root) or not target.is_file() or _is_sensitive(target):
        raise ValueError(f"Đường dẫn tệp không hợp lệ hoặc bị từ chối: {rel_path}")
    text = target.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    start_ln, end_ln = 0, 0
    if target.suffix == ".py":
        tree = ast.parse(text)
        parts = symbol_name.split(".")
        for node in ast.walk(tree):
            if len(parts) == 2 and isinstance(node, ast.ClassDef) and node.name == parts[0]:
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and child.name == parts[1]:
                        start_ln, end_ln = child.lineno, getattr(child, "end_lineno", child.lineno) or child.lineno
                        break
            elif len(parts) == 1 and isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol_name:
                start_ln, end_ln = node.lineno, getattr(node, "end_lineno", node.lineno) or node.lineno
                break
    else:
        for s in _extract_generic_symbols(text, target.suffix.lower()):
            if s["name"] == symbol_name:
                start_ln = s["start"]
                depth, seen = 0, False
                for idx in range(start_ln - 1, len(lines)):
                    depth += lines[idx].count("{") - lines[idx].count("}")
                    if "{" in lines[idx]:
                        seen = True
                    if seen and depth <= 0:
                        end_ln = idx + 1
                        break
                end_ln = end_ln or min(len(lines), start_ln + 60)
                break
    if not start_ln:
        raise ValueError(f"Không tìm thấy `{symbol_name}` trong `{rel_path}`.")
    snippet = "\n".join(f"{n:4d}: {lines[n - 1]}" for n in range(start_ln, min(end_ln, len(lines)) + 1))
    return {"ok": True, "file": rel_path, "symbol": symbol_name, "start": start_ln, "end": end_ln, "code": snippet}


def pack_files(root_dir: str | Path, rel_paths: list[str], max_chars: int = 24000) -> dict[str, Any]:
    """Đóng gói danh sách tệp chỉ định (an toàn, bỏ tệp bí mật) kèm ước lượng token."""
    root = Path(root_dir).expanduser().resolve()
    chunks: list[str] = []
    used = 0
    for rel in rel_paths:
        target = (root / rel).resolve()
        if target.is_symlink() or not inside(target, root) or not target.is_file() or _is_sensitive(target):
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
    """Điểm vào dòng lệnh tạo Repo-Map AST và đọc ký hiệu chọn lọc."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="cmd", required=True)

    pm = sub.add_parser("map", help="Tạo bản đồ AST toàn dự án")
    pm.add_argument("--root", default=".")
    pm.add_argument("--focus", default="")
    pm.add_argument("--max-chars", type=int, default=12000)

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
