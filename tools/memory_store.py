"""Bộ nhớ dự án bền vững dùng SQLite WAL + FTS5 (BM25 hỗ trợ tiếng Việt, 0 phụ thuộc ngoài)."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from .common import configure_output
except ImportError:
    from common import configure_output

VALID_KINDS = ("decision", "bugfix", "pattern", "gotcha", "preference")
SECRET_RE = re.compile(
    r"sk-(?:proj-)?[A-Za-z0-9_-]{24,}|AIza[A-Za-z0-9_-]{30,}|"
    r"gh[pousr]_[A-Za-z0-9]{24,}|-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----"
)
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_key TEXT NOT NULL,
    project_name TEXT NOT NULL,
    kind TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(project_key, kind, title)
);
CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
    title, body, tags,
    content='memories',
    content_rowid='id',
    tokenize='unicode61 remove_diacritics 2'
);
CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
    INSERT INTO memories_fts(rowid, title, body, tags)
    VALUES (new.id, new.title, new.body, new.tags);
END;
CREATE TRIGGER IF NOT EXISTS memories_ad AFTER DELETE ON memories BEGIN
    INSERT INTO memories_fts(memories_fts, rowid, title, body, tags)
    VALUES ('delete', old.id, old.title, old.body, old.tags);
END;
CREATE TRIGGER IF NOT EXISTS memories_au AFTER UPDATE ON memories BEGIN
    INSERT INTO memories_fts(memories_fts, rowid, title, body, tags)
    VALUES ('delete', old.id, old.title, old.body, old.tags);
    INSERT INTO memories_fts(rowid, title, body, tags)
    VALUES (new.id, new.title, new.body, new.tags);
END;
"""


def _utc_now() -> str:
    """Trả về dấu thời gian UTC chuẩn ISO-8601."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def default_db_path() -> Path:
    """Xác định tệp `memory.db` nằm ngoài các kho mã để tránh rò lên Git."""
    custom = os.environ.get("THAO_TOOLKIT_HOME", "").strip()
    base = Path(custom).expanduser() if custom else (Path.home() / ".thao-toolkit")
    base.mkdir(parents=True, exist_ok=True)
    return base / "memory.db"


def project_identity(project_dir: str | Path) -> tuple[str, str]:
    """Chuẩn hóa đường dẫn dự án thành cặp `(project_key, project_name)` ổn định."""
    resolved = Path(project_dir).expanduser().resolve()
    norm = str(resolved).replace("\\", "/").rstrip("/").lower()
    digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:12]
    name = resolved.name or "workspace"
    return f"{name}-{digest}", name


def _open_db(db_path: Path | None = None) -> sqlite3.Connection:
    """Mở kết nối SQLite chế độ WAL và bảo đảm lược đồ FTS5 sẵn sàng."""
    path = db_path or default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA busy_timeout=3000")
    conn.executescript(SCHEMA_SQL)
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Chuyển bản ghi SQLite sang dict chuẩn JSON."""
    return {k: row[k] for k in row.keys()}


def _build_fts_expr(query: str, operator: str = "AND") -> str:
    """Chuyển chuỗi tìm kiếm tự do thành biểu thức FTS5 an toàn, không lỗi cú pháp."""
    tokens = [tok for tok in re.findall(r"[\w]+", query, flags=re.UNICODE) if len(tok) >= 1]
    if not tokens:
        return ""
    sep = f" {operator} "
    return sep.join(f'"{tok}"*' for tok in tokens[:10])


def save_memory(
    project_dir: str | Path,
    kind: str,
    title: str,
    body: str,
    tags: str = "",
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Lưu hoặc cập nhật ghi chú ngữ cảnh dự án vào SQLite FTS5 (chặn chuỗi bí mật)."""
    clean_kind = kind.strip().lower()
    if clean_kind not in VALID_KINDS:
        raise ValueError(f"Loại ghi nhớ không hợp lệ: {kind}. Chọn: {', '.join(VALID_KINDS)}.")
    clean_title = " ".join(title.strip().split())
    clean_body = body.strip()
    clean_tags = ", ".join(t.strip() for t in tags.split(",") if t.strip())
    if not clean_title or not clean_body:
        raise ValueError("Cần nhập đủ `title` và `body` khi lưu bộ nhớ.")
    for field_text in (clean_title, clean_body, clean_tags):
        if SECRET_RE.search(field_text):
            raise ValueError("Từ chối lưu vì phát hiện chuỗi nghi ngờ chứa API key hoặc private key.")

    pkey, pname = project_identity(project_dir)
    now = _utc_now()
    with contextlib.closing(_open_db(db_path)) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO memories(project_key, project_name, kind, title, body, tags, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(project_key, kind, title) DO UPDATE SET
                    project_name=excluded.project_name,
                    body=excluded.body,
                    tags=excluded.tags,
                    updated_at=excluded.updated_at
                """,
                (pkey, pname, clean_kind, clean_title, clean_body, clean_tags, now, now),
            )
            row = conn.execute(
                "SELECT * FROM memories WHERE project_key=? AND kind=? AND title=?",
                (pkey, clean_kind, clean_title),
            ).fetchone()
            return _row_to_dict(row)


def search_memories(
    query: str = "",
    project_dir: str | Path | None = None,
    limit: int = 8,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu ghi nhớ theo FTS5 BM25 hoặc liệt kê mục mới nhất của dự án."""
    safe_limit = max(1, min(limit, 50))
    pkey = project_identity(project_dir)[0] if project_dir and str(project_dir).strip() else ""
    with contextlib.closing(_open_db(db_path)) as conn:
        if not query.strip():
            sql = "SELECT * FROM memories" + (" WHERE project_key=?" if pkey else "") + " ORDER BY updated_at DESC LIMIT ?"
            params: list[Any] = [pkey, safe_limit] if pkey else [safe_limit]
            return [_row_to_dict(r) for r in conn.execute(sql, params).fetchall()]

        for op in ("AND", "OR"):
            expr = _build_fts_expr(query, operator=op)
            if not expr:
                break
            where_proj = " AND m.project_key=?" if pkey else ""
            sql = (
                "SELECT m.* FROM memories_fts f "
                "JOIN memories m ON m.id = f.rowid "
                f"WHERE memories_fts MATCH ?{where_proj} "
                "ORDER BY bm25(memories_fts), m.updated_at DESC LIMIT ?"
            )
            params = [expr, pkey, safe_limit] if pkey else [expr, safe_limit]
            rows = conn.execute(sql, params).fetchall()
            if rows or op == "OR":
                return [_row_to_dict(r) for r in rows]

        like = f"%{query.strip()}%"
        sql = (
            "SELECT * FROM memories WHERE (title LIKE ? OR body LIKE ? OR tags LIKE ?)"
            + (" AND project_key=?" if pkey else "")
            + " ORDER BY updated_at DESC LIMIT ?"
        )
        params = [like, like, like, pkey, safe_limit] if pkey else [like, like, like, safe_limit]
        return [_row_to_dict(r) for r in conn.execute(sql, params).fetchall()]


def format_session_brief(
    project_dir: str | Path,
    limit: int = 6,
    max_chars: int = 900,
    db_path: Path | None = None,
) -> str:
    """Đóng gói ngắn gọn ký ức gần nhất của dự án để tự nạp lúc mở phiên."""
    items = search_memories(query="", project_dir=project_dir, limit=limit, db_path=db_path)
    if not items:
        return ""
    lines = [f"[Ký ức dự án `{items[0]['project_name']}` từ SQLite FTS5]:"]
    used = len(lines[0])
    for item in items:
        snippet = " ".join(str(item["body"]).split())[:130]
        entry = f"- [{item['kind']}] {item['title']}: {snippet}"
        if used + len(entry) + 1 > max_chars:
            break
        lines.append(entry)
        used += len(entry) + 1
    return "\n".join(lines) if len(lines) > 1 else ""


def delete_memory(mem_id: int, db_path: Path | None = None) -> bool:
    """Xóa một mục ký ức theo mã số `id`."""
    with contextlib.closing(_open_db(db_path)) as conn:
        with conn:
            cur = conn.execute("DELETE FROM memories WHERE id=?", (int(mem_id),))
            return cur.rowcount > 0


def list_projects(db_path: Path | None = None) -> list[dict[str, Any]]:
    """Thống kê các dự án đang có bộ nhớ lưu trong `memory.db`."""
    with contextlib.closing(_open_db(db_path)) as conn:
        rows = conn.execute(
            "SELECT project_key, project_name, COUNT(*) AS count, MAX(updated_at) AS last_updated "
            "FROM memories GROUP BY project_key, project_name ORDER BY last_updated DESC"
        ).fetchall()
        return [_row_to_dict(r) for r in rows]


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh quản lý bộ nhớ dự án SQLite FTS5."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_save = sub.add_parser("save", help="Lưu ghi chú dự án")
    p_save.add_argument("--project", default=".")
    p_save.add_argument("--kind", choices=VALID_KINDS, default="decision")
    p_save.add_argument("--title", required=True)
    p_save.add_argument("--body", required=True)
    p_save.add_argument("--tags", default="")

    p_search = sub.add_parser("search", help="Tìm kiếm FTS5")
    p_search.add_argument("--query", default="")
    p_search.add_argument("--project", default="")
    p_search.add_argument("--limit", type=int, default=8)

    p_rec = sub.add_parser("recent", help="Xem ghi chú gần nhất của dự án")
    p_rec.add_argument("--project", default=".")
    p_rec.add_argument("--limit", type=int, default=6)

    sub.add_parser("projects", help="Liệt kê dự án đã lưu")
    p_del = sub.add_parser("delete", help="Xóa 1 mục theo id")
    p_del.add_argument("--id", type=int, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "save":
        res: Any = save_memory(args.project, args.kind, args.title, args.body, args.tags)
    elif args.cmd == "search":
        res = search_memories(args.query, args.project or None, args.limit)
    elif args.cmd == "recent":
        res = search_memories("", args.project, args.limit)
    elif args.cmd == "projects":
        res = list_projects()
    else:
        res = {"deleted": delete_memory(args.id), "id": args.id}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
