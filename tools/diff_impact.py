"""Công cụ ACI tác chiến: phân tích bán kính ảnh hưởng `git diff` theo AST (`diff`) và tìm mã cô đọng (`search`)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

try:
    from .git_files import list_project_files
    from .memory_db import SECRET_RE
    from .repo_graph import CODE_EXTS, MAX_FILE_BYTES, analyze_file, is_sensitive
except ImportError:
    from git_files import list_project_files
    from memory_db import SECRET_RE
    from repo_graph import CODE_EXTS, MAX_FILE_BYTES, analyze_file, is_sensitive

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
SKIP_SEARCH_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".exe", ".dll", ".pyd", ".so",
    ".onnx", ".pt", ".pth", ".tflite", ".bin", ".zip", ".nupkg", ".db", ".sqlite", ".sqlite3",
}


def _run_git_text(root: Path, args: list[str]) -> str | None:
    """Chạy lệnh `git -C` đọc văn bản UTF-8 an toàn không đổi trạng thái kho."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=6, check=False,
        )
        return proc.stdout if proc.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def _parse_numstat(root: Path, base_ref: str) -> dict[str, tuple[int, int]]:
    """Đọc số dòng thêm/bớt cho từng tệp trong `git diff --numstat`."""
    raw = _run_git_text(root, ["diff", "--numstat", base_ref])
    if raw is None:
        raw = _run_git_text(root, ["diff", "--numstat"]) or ""
    stats: dict[str, tuple[int, int]] = {}
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) >= 3:
            add_s, del_s, rel = parts[0], parts[1], parts[-1].replace("\\", "/")
            stats[rel] = (int(add_s) if add_s.isdigit() else 0, int(del_s) if del_s.isdigit() else 0)
    return stats


def _parse_hunks_and_secrets(root: Path, base_ref: str) -> tuple[dict[str, list[tuple[int, int]]], list[str]]:
    """Trích khoảng dòng sửa đổi theo từng tệp và phát hiện bí mật mới lộ trên dòng `+`."""
    raw = _run_git_text(root, ["diff", "--unified=0", base_ref])
    if raw is None:
        raw = _run_git_text(root, ["diff", "--unified=0"]) or ""
    hunks: dict[str, list[tuple[int, int]]] = {}
    secret_hits: list[str] = []
    curr = ""
    for line in raw.splitlines():
        if line.startswith("+++ b/"):
            curr = line[6:].strip().replace("\\", "/")
        elif curr and line.startswith("@@ "):
            m = HUNK_RE.match(line)
            if m:
                start = int(m.group(1))
                span = max(1, int(m.group(2) or "1"))
                hunks.setdefault(curr, []).append((start, start + span - 1))
        elif curr and line.startswith("+") and not line.startswith("+++ ") and SECRET_RE.search(line[1:]):
            secret_hits.append(curr)
    return hunks, sorted(set(secret_hits))


def _touched_symbols(fp: Path, spans: list[tuple[int, int]]) -> list[str]:
    """Khớp khoảng dòng hunk với danh sách class/hàm AST của tệp bị sửa."""
    if not fp.is_file() or fp.suffix.lower() not in CODE_EXTS or not spans:
        return []
    _, _, _, syms = analyze_file(fp)
    hit: list[str] = []
    for sym in syms:
        s0, s1 = int(sym["start"]), max(int(sym["start"]), int(sym["end"]))
        if any(not (h1 < s0 or h0 > s1) for h0, h1 in spans):
            hit.append(str(sym["name"]))
    return hit


def _reverse_dependents(root: Path, changed_rels: set[str]) -> list[str]:
    """Tìm các tệp khác trong kho đang import trực tiếp các mô-đun vừa sửa (*Blast Radius*)."""
    stems = {Path(r).stem for r in changed_rels if Path(r).stem not in {"__init__", "index", "main", "app"}}
    no_exts = {r.rsplit(".", 1)[0] for r in changed_rels}
    dependents: list[str] = []
    for fp in list_project_files(root):
        if fp.suffix.lower() not in CODE_EXTS or is_sensitive(fp):
            continue
        rel = fp.relative_to(root).as_posix()
        if rel in changed_rels:
            continue
        try:
            if fp.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        _, _, imps, _ = analyze_file(fp)
        for imp in imps:
            clean = re.sub(r"^(?:\.\./|\./)+", "", imp.strip())
            if clean in no_exts or clean.split("/")[-1] in stems or any(ne.endswith("/" + clean) for ne in no_exts):
                dependents.append(rel)
                break
    return sorted(dependents)[:12]


def analyze_diff_impact(root_dir: str | Path, base_ref: str = "HEAD", max_chars: int = 8000) -> dict[str, Any]:
    """Phân tích `git diff` theo ký hiệu AST, cảnh báo rò rỉ bí mật và bán kính tệp phụ thuộc ngược."""
    root = Path(root_dir).expanduser().resolve()
    if not (root / ".git").exists():
        raise ValueError(f"Thư mục `{root}` chưa phải kho Git.")
    changed_paths = list_project_files(root, changed_only=True, base_ref=base_ref)
    numstat = _parse_numstat(root, base_ref)
    hunks, diff_secrets = _parse_hunks_and_secrets(root, base_ref)

    changed_rels = sorted({fp.relative_to(root).as_posix() for fp in changed_paths} | set(numstat))
    if not changed_rels:
        msg = "Cây thư mục sạch (0 thay đổi so với HEAD)."
        return {"ok": True, "changed_count": 0, "files": [], "blast_radius": [], "secrets_in_diff": [], "report_text": msg}

    entries: list[dict[str, Any]] = []
    for rel in changed_rels:
        fp = root / rel
        if fp.is_file() and rel not in numstat and not is_sensitive(fp) and fp.suffix.lower() not in SKIP_SEARCH_EXTS:
            try:
                if fp.stat().st_size <= 65536 and SECRET_RE.search(fp.read_text(encoding="utf-8-sig", errors="replace")):
                    diff_secrets.append(rel)
            except OSError:
                pass
        added, deleted = numstat.get(rel, (0, 0))
        touched = _touched_symbols(fp, hunks.get(rel, []))
        entries.append({"file": rel, "added": added, "deleted": deleted, "symbols": touched[:8]})

    blast = _reverse_dependents(root, {e["file"] for e in entries if Path(e["file"]).suffix.lower() in CODE_EXTS})
    lines = [f"## Tác động thay đổi so với `{base_ref}` ({len(entries)} tệp):"]
    for e in entries[:35]:
        sym_note = f" -> chạm: `{', '.join(e['symbols'])}`" if e["symbols"] else ""
        lines.append(f"- `{e['file']}` (+{e['added']}/-{e['deleted']}){sym_note}")
    if blast:
        lines.append(f"\n### Tệp phụ thuộc ngược cần kiểm chứng (*Blast Radius*, {len(blast)} tệp):")
        lines.append("- " + ", ".join(f"`{b}`" for b in blast))
    if diff_secrets:
        lines.append(f"\n[CẢNH BÁO BẢO MẬT] Nghi ngờ bí mật lộ trong thay đổi: {', '.join(sorted(set(diff_secrets)))}")
    report_text = "\n".join(lines)[:max_chars]
    return {
        "ok": len(diff_secrets) == 0,
        "changed_count": len(entries),
        "files": entries,
        "blast_radius": blast,
        "secrets_in_diff": sorted(set(diff_secrets)),
        "report_text": report_text,
    }


def _symbol_at_line(syms: list[dict[str, Any]], lineno: int) -> str:
    """Tìm tên class/hàm đang bao dòng `lineno` để gắn nhãn cho kết quả tìm mã."""
    for sym in syms:
        if int(sym["start"]) <= lineno <= max(int(sym["start"]), int(sym["end"])):
            return str(sym["name"])
    return ""


def compact_code_search(root_dir: str | Path, query: str, max_hits: int = 30) -> dict[str, Any]:
    """Tìm kiếm chuỗi nhanh tôn trọng `.gitignore`, bỏ tệp bí mật và gắn tên hàm bao quanh."""
    clean_q = query.strip()
    if not clean_q:
        raise ValueError("Cần nhập từ khóa `query` khi tìm kiếm mã.")
    root = Path(root_dir).expanduser().resolve()
    q_low = clean_q.lower()
    hits: list[dict[str, Any]] = []

    for fp in list_project_files(root):
        if len(hits) >= max_hits:
            break
        if is_sensitive(fp) or fp.suffix.lower() in SKIP_SEARCH_EXTS:
            continue
        try:
            if fp.stat().st_size > MAX_FILE_BYTES:
                continue
            text = fp.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        if q_low not in text.lower():
            continue
        syms = analyze_file(fp)[3] if fp.suffix.lower() in CODE_EXTS else []
        rel = fp.relative_to(root).as_posix()
        for idx, line in enumerate(text.splitlines(), start=1):
            if q_low in line.lower():
                sym = _symbol_at_line(syms, idx)
                hits.append({"file": rel, "line": idx, "symbol": sym, "snippet": line.strip()[:140]})
                if len(hits) >= max_hits:
                    break

    lines = [f"Tìm thấy {len(hits)} vị trí khớp `{clean_q}`:"] if hits else [f"Không tìm thấy `{clean_q}` trong dự án."]
    for h in hits:
        sym_tag = f" [{h['symbol']}]" if h["symbol"] else ""
        lines.append(f"- `{h['file']}:{h['line']}`{sym_tag}: {h['snippet']}")
    return {"ok": True, "query": clean_q, "count": len(hits), "hits": hits, "report_text": "\n".join(lines)}
