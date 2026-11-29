"""Đọc Git diff theo đường dẫn UTF-8 an toàn, hỗ trợ kho chưa có commit."""

from __future__ import annotations

import ast
import re
from pathlib import Path

try:
    from .git_files import _run_git
    from .memory_db import SECRET_RE
    from .path_safety import is_link, is_sensitive
except ImportError:
    from git_files import _run_git
    from memory_db import SECRET_RE
    from path_safety import is_link, is_sensitive

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def _text(root: Path, args: list[str]) -> str:
    """Chạy Git chỉ đọc; báo lỗi có kiểm soát khi thiếu Git hoặc kho hỏng."""
    proc = _run_git(root, ["-c", "core.quotePath=false", *args])
    if proc is None or proc.returncode:
        raise ValueError("Không đọc được Git diff; kiểm tra Git, kho và mốc đối chiếu.")
    return proc.stdout.decode("utf-8", errors="replace")


def _base_tree(root: Path, base_ref: str) -> str:
    """Chuyển mốc sang hash cây; dùng cây rỗng chỉ cho HEAD chưa có commit."""
    proc = _run_git(root, ["rev-parse", "--verify", "--end-of-options", f"{base_ref}^{{tree}}"])
    if proc is not None and proc.returncode == 0:
        return proc.stdout.decode("ascii").strip()
    if base_ref == "HEAD":
        symbolic = _run_git(root, ["symbolic-ref", "-q", "HEAD"])
        head = _run_git(root, ["rev-parse", "--verify", "HEAD"])
        if symbolic is not None and symbolic.returncode == 0 and head is not None and head.returncode != 0:
            return _text(root, ["hash-object", "-t", "tree", "--stdin"]).strip()
    raise ValueError("Không tìm thấy mốc Git đối chiếu hoặc Git không khả dụng.")


def _safe_path(root: Path, rel: str) -> bool:
    """Lọc tên bí mật, đường dẫn thoát kho và liên kết trước khi Git đọc nội dung."""
    raw = Path(rel)
    if not rel or raw.is_absolute() or raw.drive or ".." in raw.parts or is_sensitive(raw):
        return False
    current = root
    for part in raw.parts:
        current /= part
        if is_link(current):
            return False
    return True


def _numstat(raw: str) -> dict[str, tuple[int, int]]:
    """Đọc bản ghi NUL để giữ nguyên Unicode, tab và khoảng trắng trong tên tệp."""
    stats: dict[str, tuple[int, int]] = {}
    for record in raw.split("\0"):
        parts = record.split("\t", 2)
        if len(parts) == 3:
            added, deleted, rel = parts
            stats[rel] = (int(added) if added.isdigit() else 0, int(deleted) if deleted.isdigit() else 0)
    return stats


def _parse_patch(raw: str) -> tuple[dict[str, list[tuple[int, int]]], list[str]]:
    """Trích dòng thay đổi và tên tệp nghi có khóa, không trả nội dung khóa."""
    hunks: dict[str, list[tuple[int, int]]] = {}
    secrets: set[str] = set()
    current = ""
    for line in raw.splitlines():
        if line.startswith("diff --git "):
            current = ""
        elif line.startswith("+++ "):
            value = line[4:].removesuffix("\t")
            if value.startswith('"'):
                value = ast.literal_eval(value)
            current = value[2:] if value.startswith("b/") else ""
        elif current and (match := HUNK_RE.match(line)):
            start = int(match.group(1))
            span = max(1, int(match.group(2) or "1"))
            hunks.setdefault(current, []).append((start, start + span - 1))
        elif current and line.startswith("+") and SECRET_RE.search(line[1:]):
            secrets.add(current)
    return hunks, sorted(secrets)


def _batches(paths: list[str]) -> list[list[str]]:
    """Chia tham số thành nhóm ngắn để không vượt giới hạn lệnh Windows."""
    batches: list[list[str]] = []
    current: list[str] = []
    length = 0
    for path in paths:
        if current and length + len(path) > 6000:
            batches.append(current)
            current, length = [], 0
        current.append(":(literal)" + path)
        length += len(path) + 16
    if current:
        batches.append(current)
    return batches


def read_diff(root: Path, base_ref: str) -> tuple[dict[str, tuple[int, int]], dict[str, list[tuple[int, int]]], list[str]]:
    """Đọc thống kê và patch an toàn; tắt bộ chuyển đổi/tiện ích diff bên ngoài."""
    base = _base_tree(root, base_ref)
    options = ["diff", "--no-ext-diff", "--no-textconv", "--no-renames"]
    names = _text(root, [*options, "--name-only", "-z", base, "--"]).split("\0")
    safe_names = [rel for rel in names if _safe_path(root, rel)]
    stats: dict[str, tuple[int, int]] = {}
    hunks: dict[str, list[tuple[int, int]]] = {}
    secrets: list[str] = []
    for paths in _batches(safe_names):
        stats.update(_numstat(_text(root, [*options, "--numstat", "-z", base, "--", *paths])))
        raw = _text(root, [*options, "--src-prefix=a/", "--dst-prefix=b/", "--unified=0", base, "--", *paths])
        spans, hits = _parse_patch(raw)
        hunks.update(spans)
        secrets.extend(hits)
    return stats, hunks, sorted(set(secrets))
