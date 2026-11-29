"""Hồi quy vòng đời SQLite, nâng cấp dữ liệu cũ và lỗi khóa tệp Windows."""

from __future__ import annotations

import contextlib
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from tests.support import IsolatedToolkitTest
from tools.doctor import _check_memory_db
from tools.memory_db import default_db_path, open_db, project_identity
from tools.memory_store import delete_memory, save_handoff, save_memory, search_memories, set_memory_pin, supersede_memory
from tools.workspace_hub import build_workspace_radar


class WindowsMemoryTests(IsolatedToolkitTest):
    """Sử dụng kết nối và tệp SQLite thật, luôn nằm trong thư mục tạm."""

    def test_default_path_and_empty_radar_do_not_create_database(self) -> None:
        self.assertEqual(default_db_path(), self.db_path)
        self.assertFalse(self.db_path.parent.exists())
        self.assertEqual(build_workspace_radar(self.root)["project_count"], 0)
        self.assertFalse(self.db_path.exists())

    def test_failed_initialization_closes_connection_and_rolls_back(self) -> None:
        self.db_path.parent.mkdir()
        conn = sqlite3.connect(self.db_path)
        with patch("tools.memory_db.sqlite3.connect", return_value=conn):
            with patch("tools.memory_db.ensure_v2_columns", side_effect=sqlite3.OperationalError("fixture migration failure")):
                with self.assertRaises(sqlite3.OperationalError):
                    open_db(self.db_path)
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
        with contextlib.closing(sqlite3.connect(self.db_path)) as reopened:
            self.assertIsNone(reopened.execute("SELECT name FROM sqlite_master WHERE name='memories'").fetchone())
        renamed = self.db_path.with_name("renamed.db")
        self.db_path.rename(renamed)
        renamed.unlink()

    def test_corrupt_database_releases_handle(self) -> None:
        self.db_path.parent.mkdir()
        self.db_path.write_bytes(b"fixture-not-sqlite")
        with self.assertRaises(sqlite3.DatabaseError):
            open_db(self.db_path)
        self.db_path.unlink()
        self.assertFalse(self.db_path.exists())

    def test_v1_rows_are_searchable_after_atomic_migration(self) -> None:
        self.db_path.parent.mkdir()
        pkey, pname = project_identity(self.root)
        with contextlib.closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute("CREATE TABLE memories (id INTEGER PRIMARY KEY, project_key TEXT, project_name TEXT, "
                         "kind TEXT, title TEXT, body TEXT, tags TEXT, created_at TEXT, updated_at TEXT, "
                         "UNIQUE(project_key,kind,title))")
            conn.execute("INSERT INTO memories VALUES (1, ?, ?, 'decision', 'Ghi chú cũ', 'Tìm kiếm tiếng Việt', '', '2020', '2020')", (pkey, pname))
        hits = search_memories("tieng viet", self.root, db_path=self.db_path)
        self.assertEqual([item["id"] for item in hits], [1])
        save_memory(self.root, "decision", "Ghi chú cũ", "Đã nâng cấp", db_path=self.db_path)
        self.assertEqual(len(search_memories("nang cap", self.root, db_path=self.db_path)), 1)
        self.assertTrue(delete_memory(1, self.db_path))
        self.assertEqual(search_memories("nang cap", db_path=self.db_path), [])

    def test_current_schema_read_does_not_acquire_write_lock(self) -> None:
        save_memory(self.root, "decision", "SQLite", "Bản ghi đã commit", db_path=self.db_path)
        with contextlib.closing(open_db(self.db_path)) as writer:
            writer.execute("BEGIN IMMEDIATE")
            writer.execute("UPDATE memories SET body='chưa commit'")
            with contextlib.closing(open_db(self.db_path)) as reader:
                self.assertEqual(reader.execute("SELECT body FROM memories").fetchone()[0], "Bản ghi đã commit")
            writer.rollback()

    def test_concurrent_writes_and_fts_remain_consistent(self) -> None:
        with contextlib.closing(open_db(self.db_path)):
            pass

        def write(index: int) -> int:
            return int(save_memory(self.root, "pattern", f"Mục {index}", "Windows đồng thời", db_path=self.db_path)["id"])

        with ThreadPoolExecutor(max_workers=4) as pool:
            ids = list(pool.map(write, range(12)))
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(len(search_memories("dong thoi", limit=50, db_path=self.db_path)), 12)
        self.assertTrue(_check_memory_db(self.db_path)["ok"])

    def test_doctor_uri_escapes_hash_percent_and_unicode(self) -> None:
        target = self.base / "mục # 20%" / "memory.db"
        save_memory(self.root, "gotcha", "URI", "Kiểm tra Unicode", db_path=target)
        report = _check_memory_db(target)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["rows"], 1)
        target.rename(target.with_suffix(".renamed"))

    def test_all_memory_mutations_release_files_and_keep_fts(self) -> None:
        item = save_handoff(self.root, "Đã xong", db_path=self.db_path)
        self.assertTrue(set_memory_pin(item["id"], db_path=self.db_path))
        self.assertTrue(supersede_memory(item["id"], db_path=self.db_path))
        self.assertEqual(search_memories(db_path=self.db_path), [])
        self.assertEqual(len(search_memories(include_archived=True, db_path=self.db_path)), 1)
        self.assertTrue(delete_memory(item["id"], self.db_path))
        self.assertEqual(search_memories(db_path=self.db_path), [])
        self.db_path.rename(self.db_path.with_suffix(".renamed"))
