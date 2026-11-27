"""Nghiệp vụ bộ nhớ dự án phân tầng (Tiered Memory): Handoff tự thay thế, Ghim lõi, FTS5 & Umbrella Hub."""

from __future__ import annotations

import argparse
import contextlib
import json
from pathlib import Path
from typing import Any

try:
    from .common import configure_output
    from .git_files import git_head_summary
    from .memory_db import (
        SECRET_RE, VALID_KINDS, build_fts_expr, default_db_path,
        is_handoff_item, open_db, project_identity, row_to_dict, smart_clip, utc_now,
    )
    from .workspace_hub import format_umbrella_brief
except ImportError:
    from common import configure_output
    from git_files import git_head_summary
    from memory_db import (
        SECRET_RE, VALID_KINDS, build_fts_expr, default_db_path,
        is_handoff_item, open_db, project_identity, row_to_dict, smart_clip, utc_now,
    )
    from workspace_hub import format_umbrella_brief


def save_memory(
    project_dir: str | Path,
    kind: str,
    title: str,
    body: str,
    tags: str = "",
    pinned: bool | None = None,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Lưu hoặc cập nhật ký ức dự án; tự động thay thế các bản `handoff` cũ cùng dự án."""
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
    now = utc_now()
    pin_flag = 1 if pinned else 0
    with contextlib.closing(open_db(db_path)) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO memories(project_key, project_name, kind, title, body, tags, status, pinned, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?, ?)
                ON CONFLICT(project_key, kind, title) DO UPDATE SET
                    project_name=excluded.project_name, body=excluded.body, tags=excluded.tags,
                    status='active', superseded_by=NULL,
                    pinned=CASE WHEN ? IS NULL THEN memories.pinned ELSE excluded.pinned END,
                    updated_at=excluded.updated_at
                """,
                (pkey, pname, clean_kind, clean_title, clean_body, clean_tags, pin_flag, now, now, pinned),
            )
            saved = conn.execute(
                "SELECT * FROM memories WHERE project_key=? AND kind=? AND title=?",
                (pkey, clean_kind, clean_title),
            ).fetchone()
            new_id = int(saved["id"])
            if clean_kind == "handoff":
                conn.execute(
                    "UPDATE memories SET status='superseded', superseded_by=?, updated_at=? "
                    "WHERE project_key=? AND kind='handoff' AND id<>? AND status='active'",
                    (new_id, now, pkey, new_id),
                )
            return row_to_dict(saved)


def save_handoff(
    project_dir: str | Path,
    summary: str,
    next_steps: str = "",
    verify_cmd: str = "",
    title: str = "Bàn giao phiên hiện hành",
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Đóng gói bàn giao phiên có cấu trúc kèm trạng thái nhánh Git thực tế của kho mã."""
    proj_path = Path(project_dir).expanduser().resolve()
    git_meta = git_head_summary(proj_path)
    parts: list[str] = []
    if git_meta["is_git"]:
        parts.append(f"Git: {git_meta['branch']}@{git_meta['commit']} (dirty={git_meta['dirty_count']})")
    parts.append(f"Đã chốt: {summary.strip()}")
    if next_steps.strip():
        parts.append(f"Tiếp theo: {next_steps.strip()}")
    if verify_cmd.strip():
        parts.append(f"Kiểm chứng: {verify_cmd.strip()}")
    return save_memory(proj_path, "handoff", title, " | ".join(parts), tags="handoff, state", db_path=db_path)


def set_memory_pin(mem_id: int, pinned: bool = True, db_path: Path | None = None) -> bool:
    """Ghim hoặc bỏ ghim một quyết định/quy ước lõi để luôn ưu tiên nạp lúc mở phiên."""
    with contextlib.closing(open_db(db_path)) as conn:
        with conn:
            cur = conn.execute("UPDATE memories SET pinned=?, updated_at=? WHERE id=?", (1 if pinned else 0, utc_now(), int(mem_id)))
            return cur.rowcount > 0


def supersede_memory(old_id: int, new_id: int | None = None, db_path: Path | None = None) -> bool:
    """Đánh dấu một bản ghi cũ đã lỗi thời (`superseded`) nhưng vẫn giữ trong lịch sử FTS5."""
    with contextlib.closing(open_db(db_path)) as conn:
        with conn:
            cur = conn.execute(
                "UPDATE memories SET status='superseded', superseded_by=?, updated_at=? WHERE id=?",
                (new_id, utc_now(), int(old_id)),
            )
            return cur.rowcount > 0


def curate_memories(project_dir: str | Path, apply: bool = False, db_path: Path | None = None) -> dict[str, Any]:
    """Rà soát (mặc định xem trước `apply=False`) và hạ cấp các bản bàn giao cũ trùng lặp của dự án."""
    pkey, pname = project_identity(project_dir)
    with contextlib.closing(open_db(db_path)) as conn:
        rows = conn.execute(
            "SELECT * FROM memories WHERE project_key=? AND status='active' ORDER BY updated_at DESC, id DESC",
            (pkey,),
        ).fetchall()
        items = [row_to_dict(r) for r in rows]
        handoffs = [it for it in items if is_handoff_item(it)]
        if len(handoffs) <= 1:
            return {"ok": True, "mode": "apply" if apply else "dry-run", "project": pname, "kept_handoff_id": handoffs[0]["id"] if handoffs else None, "candidates": [], "superseded_count": 0}
        keeper, stale = handoffs[0], handoffs[1:]
        if apply:
            now = utc_now()
            with conn:
                for item in stale:
                    conn.execute(
                        "UPDATE memories SET status='superseded', superseded_by=?, updated_at=? WHERE id=?",
                        (keeper["id"], now, int(item["id"])),
                    )
        return {
            "ok": True, "mode": "apply" if apply else "dry-run", "project": pname,
            "kept_handoff_id": keeper["id"], "kept_title": keeper["title"],
            "candidates": [{"id": c["id"], "title": c["title"]} for c in stale],
            "superseded_count": len(stale) if apply else 0,
        }


def search_memories(
    query: str = "",
    project_dir: str | Path | None = None,
    limit: int = 8,
    include_archived: bool = False,
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu ký ức dự án theo BM25 FTS5; mặc định chỉ trả các bản ghi `active` còn hiệu lực."""
    safe_limit = max(1, min(limit, 50))
    pkey = project_identity(project_dir)[0] if project_dir and str(project_dir).strip() else ""
    active_sql = "" if include_archived else " AND status='active'"
    active_fts = "" if include_archived else " AND m.status='active'"

    with contextlib.closing(open_db(db_path)) as conn:
        if not query.strip():
            where = "WHERE 1=1" + (" AND project_key=?" if pkey else "") + active_sql
            sql = f"SELECT * FROM memories {where} ORDER BY pinned DESC, updated_at DESC LIMIT ?"
            params: list[Any] = [pkey, safe_limit] if pkey else [safe_limit]
            return [row_to_dict(r) for r in conn.execute(sql, params).fetchall()]

        for op in ("AND", "OR"):
            expr = build_fts_expr(query, operator=op)
            if not expr:
                break
            where_proj = " AND m.project_key=?" if pkey else ""
            sql = (
                "SELECT m.* FROM memories_fts f JOIN memories m ON m.id = f.rowid "
                f"WHERE memories_fts MATCH ?{where_proj}{active_fts} "
                "ORDER BY bm25(memories_fts), m.pinned DESC, m.updated_at DESC LIMIT ?"
            )
            params = [expr, pkey, safe_limit] if pkey else [expr, safe_limit]
            rows = conn.execute(sql, params).fetchall()
            if rows or op == "OR":
                return [row_to_dict(r) for r in rows]

        like = f"%{query.strip()}%"
        sql = (
            "SELECT * FROM memories WHERE (title LIKE ? OR body LIKE ? OR tags LIKE ?)"
            + (" AND project_key=?" if pkey else "")
            + active_sql
            + " ORDER BY pinned DESC, updated_at DESC LIMIT ?"
        )
        params = [like, like, like, pkey, safe_limit] if pkey else [like, like, like, safe_limit]
        return [row_to_dict(r) for r in conn.execute(sql, params).fetchall()]


def format_session_brief(
    project_dir: str | Path,
    limit: int = 6,
    max_chars: int = 1200,
    db_path: Path | None = None,
) -> str:
    """Tạo tóm tắt phân tầng lúc mở phiên; tự gom ký ức từ các dự án con nếu mở thư mục mẹ."""
    proj_path = Path(project_dir).expanduser().resolve()
    pool = search_memories(query="", project_dir=proj_path, limit=max(limit * 4, 20), db_path=db_path)
    if not pool:
        if not (proj_path / ".git").exists():
            return format_umbrella_brief(proj_path, max_chars=max_chars, db_path=db_path)
        return ""

    by_recency = sorted(pool, key=lambda x: str(x.get("updated_at", "")), reverse=True)
    latest_handoff = next((it for it in by_recency if is_handoff_item(it)), None)

    selected: list[tuple[str, dict[str, Any], int]] = []
    if latest_handoff is not None:
        selected.append(("BÀN GIAO", latest_handoff, 420))
    for item in pool:
        if len(selected) >= limit:
            break
        if (latest_handoff is not None and item["id"] == latest_handoff["id"]) or is_handoff_item(item):
            continue
        badge = f"GHIM/{item['kind']}" if item.get("pinned") else str(item["kind"])
        selected.append((badge, item, 220))

    lines = [f"[Ký ức dự án `{pool[0]['project_name']}` (Tiered SQLite FTS5)]:"]
    used = len(lines[0])
    for badge, item, clip_len in selected:
        entry = f"- [{badge}] {item['title']}: {smart_clip(str(item['body']), clip_len)}"
        if used + len(entry) + 1 > max_chars and len(lines) > 1:
            break
        lines.append(entry)
        used += len(entry) + 1
    return "\n".join(lines) if len(lines) > 1 else ""


def delete_memory(mem_id: int, db_path: Path | None = None) -> bool:
    """Xóa hẳn một mục ký ức theo mã số `id`."""
    with contextlib.closing(open_db(db_path)) as conn:
        with conn:
            return conn.execute("DELETE FROM memories WHERE id=?", (int(mem_id),)).rowcount > 0


def list_projects(db_path: Path | None = None) -> list[dict[str, Any]]:
    """Thống kê các dự án đang có bộ nhớ lưu trong `memory.db` (tách số bản ghi đang hiệu lực)."""
    with contextlib.closing(open_db(db_path)) as conn:
        rows = conn.execute(
            "SELECT project_key, project_name, COUNT(*) AS count, "
            "SUM(CASE WHEN status='active' THEN 1 ELSE 0 END) AS active_count, "
            "MAX(updated_at) AS last_updated "
            "FROM memories GROUP BY project_key, project_name ORDER BY last_updated DESC"
        ).fetchall()
        return [row_to_dict(r) for r in rows]


def _build_parser() -> argparse.ArgumentParser:
    """Khởi tạo bộ phân tích tham số dòng lệnh cho công cụ quản lý bộ nhớ."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_save = sub.add_parser("save", help="Lưu ghi chú dự án")
    p_save.add_argument("--project", default=".")
    p_save.add_argument("--kind", choices=VALID_KINDS, default="decision")
    p_save.add_argument("--title", required=True)
    p_save.add_argument("--body", required=True)
    p_save.add_argument("--tags", default="")
    p_save.add_argument("--pin", action="store_true")

    p_ho = sub.add_parser("handoff", help="Lưu bàn giao phiên kèm trạng thái Git tự động")
    p_ho.add_argument("--project", default=".")
    p_ho.add_argument("--summary", required=True)
    p_ho.add_argument("--next", default="")
    p_ho.add_argument("--verify", default="")

    p_cur = sub.add_parser("curate", help="Dọn các bản bàn giao cũ trùng lặp (mặc định xem trước)")
    p_cur.add_argument("--project", default=".")
    p_cur.add_argument("--apply", action="store_true")

    p_search = sub.add_parser("search", help="Tìm kiếm FTS5")
    p_search.add_argument("--query", default="")
    p_search.add_argument("--project", default="")
    p_search.add_argument("--limit", type=int, default=8)
    p_search.add_argument("--all", action="store_true")

    sub.add_parser("brief", help="Xem tóm tắt phân tầng đầu phiên").add_argument("--project", default=".")
    p_rec = sub.add_parser("recent", help="Xem ghi chú hiệu lực gần nhất")
    p_rec.add_argument("--project", default=".")
    p_rec.add_argument("--limit", type=int, default=6)
    sub.add_parser("projects", help="Liệt kê dự án đã lưu")

    p_pin = sub.add_parser("pin", help="Ghim hoặc bỏ ghim theo id")
    p_pin.add_argument("--id", type=int, required=True)
    p_pin.add_argument("--unpin", action="store_true")
    sub.add_parser("supersede", help="Đánh dấu lỗi thời theo id").add_argument("--id", type=int, required=True)
    sub.add_parser("delete", help="Xóa 1 mục theo id").add_argument("--id", type=int, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh quản lý bộ nhớ dự án phân tầng SQLite FTS5."""
    configure_output()
    args = _build_parser().parse_args(argv)
    if args.cmd == "save":
        res: Any = save_memory(args.project, args.kind, args.title, args.body, args.tags, pinned=True if args.pin else None)
    elif args.cmd == "handoff":
        res = save_handoff(args.project, args.summary, next_steps=args.next, verify_cmd=args.verify)
    elif args.cmd == "curate":
        res = curate_memories(args.project, apply=args.apply)
    elif args.cmd == "search":
        res = search_memories(args.query, args.project or None, args.limit, include_archived=args.all)
    elif args.cmd == "brief":
        print(format_session_brief(args.project) or "(Chưa có ký ức cho dự án này)")
        return 0
    elif args.cmd == "recent":
        res = search_memories("", args.project, args.limit)
    elif args.cmd == "projects":
        res = list_projects()
    elif args.cmd == "pin":
        res = {"pinned": not args.unpin, "updated": set_memory_pin(args.id, pinned=not args.unpin), "id": args.id}
    elif args.cmd == "supersede":
        res = {"superseded": supersede_memory(args.id), "id": args.id}
    else:
        res = {"deleted": delete_memory(args.id), "id": args.id}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
