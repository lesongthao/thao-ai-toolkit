"""Tầng kết nối SQLite WAL, lược đồ FTS5, nâng cấp cột tương thích ngược và tiện ích chuỗi cho bộ nhớ dự án."""

from __future__ import annotations

import contextlib
import hashlib
import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VALID_KINDS = ("handoff", "decision", "bugfix", "pattern", "gotcha", "preference")
HANDOFF_HINT_RE = re.compile(r"(?:\bhandoff\b|bàn giao|ban giao|\bcheckpoint\b|tiếp nhận bàn giao)", re.IGNORECASE)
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
    status TEXT NOT NULL DEFAULT 'active',
    pinned INTEGER NOT NULL DEFAULT 0,
    superseded_by INTEGER,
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


def utc_now() -> str:
    """Trả về dấu thời gian UTC chuẩn ISO-8601."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def default_db_path() -> Path:
    """Xác định tệp `memory.db` nằm ngoài các kho mã để tránh rò lên Git."""
    custom = os.environ.get("THAO_TOOLKIT_HOME", "").strip()
    base = Path(custom).expanduser() if custom else (Path.home() / ".thao-toolkit")
    return base / "memory.db"


def project_identity(project_dir: str | Path) -> tuple[str, str]:
    """Chuẩn hóa đường dẫn dự án thành cặp `(project_key, project_name)` ổn định."""
    resolved = Path(project_dir).expanduser().resolve()
    norm = str(resolved).replace("\\", "/").rstrip("/").lower()
    digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()[:12]
    name = resolved.name or "workspace"
    return f"{name}-{digest}", name


def ensure_v2_columns(conn: sqlite3.Connection) -> None:
    """Nâng cấp lược đồ không phá hủy cho CSDL v1.0 sẵn có (bảo toàn 100% dữ liệu cũ)."""
    existing = {row[1] for row in conn.execute("PRAGMA table_info(memories)").fetchall()}
    migrations = (
        ("status", "ALTER TABLE memories ADD COLUMN status TEXT NOT NULL DEFAULT 'active'"),
        ("pinned", "ALTER TABLE memories ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0"),
        ("superseded_by", "ALTER TABLE memories ADD COLUMN superseded_by INTEGER"),
    )
    for col_name, ddl in migrations:
        if col_name not in existing:
            conn.execute(ddl)


def open_db(db_path: Path | None = None) -> sqlite3.Connection:
    """Mở kết nối SQLite chế độ WAL và bảo đảm lược đồ phân tầng v2.0 + FTS5 sẵn sàng."""
    path = db_path or default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with contextlib.ExitStack() as stack:
        conn = stack.enter_context(contextlib.closing(sqlite3.connect(str(path), timeout=5.0)))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=3000")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        _initialize_schema(conn)
        stack.pop_all()
        return conn


def _initialize_schema(conn: sqlite3.Connection) -> None:
    """Chỉ nâng cấp khi thiếu lược đồ; tái lập FTS cho dữ liệu cũ trong cùng giao dịch."""
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master")}
    columns = {r[1] for r in conn.execute("PRAGMA table_info(memories)")}
    required = {"memories", "memories_fts", "memories_ai", "memories_ad", "memories_au"}
    if required <= names and {"status", "pinned", "superseded_by"} <= columns:
        return
    with conn:
        conn.executescript("BEGIN IMMEDIATE;\n" + SCHEMA_SQL)
        ensure_v2_columns(conn)
        conn.execute("INSERT INTO memories_fts(memories_fts) VALUES ('rebuild')")


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Chuyển bản ghi SQLite sang từ điển chuẩn JSON."""
    return {k: row[k] for k in row.keys()}


def smart_clip(text: str, limit: int) -> str:
    """Cắt gọn văn bản tại ranh giới từ thay vì chém cụt giữa chữ hoặc mã commit."""
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    cut = compact[: max(1, limit - 1)]
    space_idx = cut.rfind(" ")
    if space_idx >= limit // 2:
        cut = cut[:space_idx]
    return cut.rstrip(" ,;:|.-") + "…"


def is_handoff_item(item: dict[str, Any]) -> bool:
    """Nhận diện bản ghi bàn giao phiên (cả chuẩn `kind='handoff'` mới lẫn tiêu đề Handoff cũ)."""
    if item.get("kind") == "handoff":
        return True
    return bool(HANDOFF_HINT_RE.search(str(item.get("title", "")).strip()))


def build_fts_expr(query: str, operator: str = "AND") -> str:
    """Chuyển chuỗi tìm kiếm tự do thành biểu thức FTS5 an toàn, không lỗi cú pháp."""
    tokens = [tok for tok in re.findall(r"[\w]+", query, flags=re.UNICODE) if len(tok) >= 1]
    return f" {operator} ".join(f'"{tok}"*' for tok in tokens[:10]) if tokens else ""
