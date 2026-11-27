"""Bộ phân tích ký hiệu mã nguồn 1 lượt (Python AST + Decorator Route/Tool, TS Brace-Aware) và PageRank."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Any

CODE_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".c", ".cpp", ".cc", ".h", ".hpp", ".ino", ".go", ".rs",
}
MAX_FILE_BYTES = 256 * 1024
HTTP_METHODS = {"get", "post", "put", "patch", "delete", "websocket"}
TS_SYM_RE = re.compile(
    r"^(?:export\s+(?:default\s+)?)?(?:async\s+)?(function|class|interface|type|const)\s+"
    r"([A-Za-z_]\w*)(?:\s*:\s*[^=\n]{1,80})?\s*"
    r"(\([^\n;]{0,100}\)|=\s*(?:async\s*)?(?:\([^\n;]{0,100}\)|[A-Za-z_]\w*)(?:\s*:\s*[^\n={;]{1,40})?\s*=>)?"
)
TS_METHOD_RE = re.compile(
    r"^(?:(?:public|private|protected|static|readonly|override)\s+)*(?:async\s+)?([A-Za-z_]\w*)\s*\([^\n;{}]{0,80}\)"
)
TS_CTRL_WORDS = {"if", "for", "while", "switch", "catch", "else", "return", "constructor"}
C_SYM_RE = re.compile(
    r"^(?:(?:static|inline|virtual|extern|constexpr)\s+)*"
    r"(class|struct|enum|[A-Za-z_][\w:*&<>\s]{1,40})\s+([A-Za-z_]\w*)\s*(\([^\n;{}]{0,80}\))?\s*\{"
)
GENERIC_IMPORT_RE = re.compile(
    r"""(?:import\s+[^'"]*?from\s+['"]([^'"]+)['"]|require\(\s*['"]([^'"]+)['"]\s*\)|#include\s+["<]([^">]+)[">])"""
)


def is_sensitive(path: Path) -> bool:
    """Chặn đọc các tệp chứa bí mật môi trường hoặc khóa riêng tư."""
    low = path.name.lower()
    return low.startswith(".env") or low == "auth.json" or path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}


def _py_sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Tạo chuỗi chữ ký gọn gồm nhãn FastAPI/Agent decorator, tham số và kiểu trả về."""
    tag = _decorator_tag(node)
    args = [a.arg for a in node.args.posonlyargs] + [a.arg for a in node.args.args]
    if node.args.kwonlyargs:
        args.extend(a.arg for a in node.args.kwonlyargs)
    ret = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
    return f"{tag}{prefix}{node.name}({', '.join(args[:6])}{', ...' if len(args) > 6 else ''}){ret}"


def _decorator_tag(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Nhận diện route FastAPI (`@router.post("/...")`) hoặc `@tool` để hiển thị ngay trên Repo-Map."""
    for dec in node.decorator_list:
        if isinstance(dec, ast.Name) and dec.id == "tool":
            return "[@tool] "
        if isinstance(dec, ast.Attribute) and dec.attr == "tool":
            return "[@tool] "
        if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
            attr = dec.func.attr.lower()
            if attr == "tool":
                return "[@tool] "
            if attr in HTTP_METHODS and dec.args and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str):
                return f"[{attr.upper()} {dec.args[0].value}] "
    return ""


def _first_doc_line(node: ast.AST) -> str:
    """Lấy dòng đầu tiên của docstring để hiển thị trong chế độ `outline`."""
    doc = ast.get_docstring(node) or ""
    first = doc.strip().splitlines()[0].strip() if doc.strip() else ""
    return f" — {first[:90]}" if first else ""


def parse_python(text: str) -> tuple[list[str], list[dict[str, Any]]]:
    """Đọc 1 lượt AST Python để trích cả danh sách module import lẫn ký hiệu class/hàm/route."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [], []
    imports: list[str] = []
    items: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name.replace(".", "/") for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base_mod = node.module.replace(".", "/") if node.module else ""
            if base_mod:
                imports.append(base_mod)
            for alias in node.names:
                if alias.name != "*":
                    imports.append(f"{base_mod}/{alias.name}" if base_mod else alias.name)
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
            methods = [m.name for m in node.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
            pub_m = [f"{m}()" for m in methods if not m.startswith("_") or m == "__init__"]
            shown_m = pub_m[:7] or [f"{m}()" for m in methods[:5]]
            m_note = f" [{', '.join(shown_m)}{', ...' if len(methods) > len(shown_m) else ''}]" if shown_m else ""
            items.append({
                "name": node.name, "kind": "class", "public": not node.name.startswith("_"),
                "sig": f"class {node.name}{m_note}", "doc": _first_doc_line(node), "start": node.lineno, "end": end_ln,
            })
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
            items.append({
                "name": node.name, "kind": "func", "public": not node.name.startswith("_"),
                "sig": _py_sig(node), "doc": _first_doc_line(node), "start": node.lineno, "end": end_ln,
            })
    return imports, items


def _close_generic_block(blk: dict[str, Any] | None, end_ln: int) -> None:
    """Chốt dòng kết thúc và gắn danh sách phương thức cho block class TS/JS khi đóng dấu ngoặc."""
    if blk is None:
        return
    blk["item"]["end"] = end_ln
    methods: list[str] = blk.get("methods", [])
    if methods:
        shown = [f"{m}()" for m in methods[:7]]
        more = f", ... (+{len(methods) - 7})" if len(methods) > 7 else ""
        blk["item"]["sig"] = f"{blk['item']['sig']} [{', '.join(shown)}{more}]"


def parse_generic(text: str, ext: str) -> tuple[list[str], list[dict[str, Any]]]:
    """Trích import, khối bao dòng `{...}` và phương thức class cho TS/JS, C/C++ trong 1 lượt."""
    imports = [next(g for g in m.groups() if g) for m in GENERIC_IMPORT_RE.finditer(text)]
    is_ts = ext in {".ts", ".tsx", ".js", ".jsx", ".mjs"}
    pattern = TS_SYM_RE if is_ts else C_SYM_RE
    items: list[dict[str, Any]] = []
    depth, active = 0, None
    for idx, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        prev_depth = depth
        if is_ts and active and active["kind"] == "class" and prev_depth == active["body_depth"] and "{" in stripped:
            mm = TS_METHOD_RE.match(stripped)
            if mm and mm.group(1) not in TS_CTRL_WORDS and len(active["methods"]) < 16:
                active["methods"].append(mm.group(1))
        if prev_depth == 0 and stripped and not stripped.startswith(("//", "/*", "*", "if ", "for ", "while ", "switch ")):
            m = pattern.match(stripped)
            if m and not (m.group(1).strip() == "const" and not (m.group(3) or "").strip()):
                kind_tok, name = m.group(1).strip(), m.group(2).strip()
                item = {
                    "name": name, "kind": "class" if kind_tok in {"class", "interface", "struct"} else "func",
                    "public": stripped.startswith("export ") or not name.startswith("_"),
                    "sig": f"{kind_tok} {name}{(m.group(3) or '').strip()}", "doc": "", "start": idx, "end": idx,
                }
                items.append(item)
                if "{" in raw or kind_tok in {"class", "interface", "struct", "function"}:
                    active = {"item": item, "kind": kind_tok, "base_depth": prev_depth, "body_depth": prev_depth + 1, "seen_open": "{" in raw, "methods": []}
        depth += raw.count("{") - raw.count("}")
        if active is not None:
            active["seen_open"] = active["seen_open"] or ("{" in raw)
            if active["seen_open"] and depth <= active["base_depth"]:
                _close_generic_block(active, idx)
                active = None
    return imports, items


def analyze_file(path: Path) -> tuple[int, int, list[str], list[dict[str, Any]]]:
    """Đọc tệp nguồn đúng 1 lần duy nhất, trả `(số ký tự, số dòng, imports, danh sách ký hiệu)`."""
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    line_cnt = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    imports, syms = parse_python(text) if path.suffix.lower() == ".py" else parse_generic(text, path.suffix.lower())
    syms.sort(key=lambda s: (0 if s["public"] else 1, 0 if s["kind"] == "class" else 1, s["start"]))
    return len(text), line_cnt, imports, syms


def compute_centrality(rels: list[str], imports_map: dict[str, list[str]]) -> dict[str, float]:
    """Tính độ trung tâm PageRank nhẹ trên đồ thị phụ thuộc nội bộ để đẩy tệp kiến trúc lõi lên đầu."""
    n = len(rels)
    if n == 0:
        return {}
    by_no_ext: dict[str, list[str]] = {}
    by_stem: dict[str, list[str]] = {}
    for rel in rels:
        no_ext = rel.rsplit(".", 1)[0]
        by_no_ext.setdefault(no_ext, []).append(rel)
        if no_ext.endswith(("/__init__", "/index")):
            by_no_ext.setdefault(no_ext.rsplit("/", 1)[0], []).append(rel)
        stem = Path(rel).stem
        if stem not in {"__init__", "index", "utils", "common", "types"}:
            by_stem.setdefault(stem, []).append(rel)

    out_edges: dict[str, set[str]] = {r: set() for r in rels}
    for src, raw_imps in imports_map.items():
        src_dir = Path(src).parent.as_posix()
        for imp in raw_imps:
            clean = re.sub(r"^(?:\.\./|\./)+", "", imp.strip())
            if not clean:
                continue
            candidates = list(by_no_ext.get(Path(src_dir, imp).as_posix(), [])) if imp.startswith(".") and src_dir != "." else []
            for key in (clean, f"src/{clean}", clean.split("/")[-1]):
                candidates.extend(by_no_ext.get(key, []))
            if not candidates and "/" not in clean:
                candidates.extend(by_stem.get(clean, []))
            for dst in candidates:
                if dst != src:
                    out_edges[src].add(dst)

    ranks = {r: 1.0 / n for r in rels}
    base = (1.0 - 0.85) / n
    for _ in range(8):
        nxt = {r: base for r in rels}
        for src, targets in out_edges.items():
            if targets:
                share = 0.85 * ranks[src] / len(targets)
                for dst in targets:
                    nxt[dst] += share
        ranks = nxt
    return {r: ranks[r] * float(n) for r in rels}


def score_file(rel: str, focus_terms: list[str], syms: list[dict[str, Any]], centrality: float) -> float:
    """Kết hợp điểm trung tâm đồ thị, vai trò thư mục kiến trúc, số ký hiệu public và từ khóa `focus`."""
    low = rel.lower()
    pub_cnt = sum(1 for s in syms if s["public"])
    cls_cnt = sum(1 for s in syms if s["kind"] == "class" and s["public"])
    score = centrality * 4.5 + min(pub_cnt, 10) * 0.35 + min(cls_cnt, 5) * 0.8
    if low.startswith(("src/", "app/", "core/", "tools/", "lib/", "backend/")):
        score += 2.2
    if any(tok in low for tok in ("main.", "app.", "server.", "router", "service", "store", "schema", "engine")):
        score += 1.8
    if not any(t in low for t in focus_terms):
        if low.startswith(("tests/", "test/", "benchmarks/", "examples/", "migrations/")):
            score -= 4.0
        elif low.startswith("scripts/") or "log_" in low:
            score -= 2.5
    for term in focus_terms:
        if term in low:
            score += 14.0
        score += sum(3.5 for s in syms if term in s["sig"].lower())
    return score
