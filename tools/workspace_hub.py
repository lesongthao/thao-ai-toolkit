"""Trí tuệ Không gian Mẹ Đa Dự Án (*Umbrella Workspace Hub*): Radar dự án con & tổng hợp ký ức đầu phiên."""

from __future__ import annotations

from pathlib import Path
from typing import Any

try:
    from .git_files import discover_workspace_projects, git_head_summary
    from .path_safety import project_root
    from .memory_db import is_handoff_item, open_db, project_identity, row_to_dict, smart_clip
except ImportError:
    from git_files import discover_workspace_projects, git_head_summary
    from path_safety import project_root
    from memory_db import is_handoff_item, open_db, project_identity, row_to_dict, smart_clip

import contextlib


def _load_memory_stats(db_path: Path | None = None) -> dict[str, dict[str, Any]]:
    """Đọc thống kê số bản ghi hiệu lực và thời điểm cập nhật mới nhất theo từng `project_key`."""
    stats: dict[str, dict[str, Any]] = {}
    with contextlib.closing(open_db(db_path)) as conn:
        rows = conn.execute(
            "SELECT project_key, SUM(CASE WHEN status='active' THEN 1 ELSE 0 END) AS active_count, "
            "MAX(updated_at) AS last_updated FROM memories GROUP BY project_key"
        ).fetchall()
        for r in rows:
            stats[str(r["project_key"])] = row_to_dict(r)
    return stats


def _latest_project_highlight(project_key: str, db_path: Path | None = None) -> dict[str, Any] | None:
    """Lấy bản bàn giao mới nhất (hoặc ghi chú ghim/mới nhất) của một dự án con."""
    with contextlib.closing(open_db(db_path)) as conn:
        rows = conn.execute(
            "SELECT * FROM memories WHERE project_key=? AND status='active' "
            "ORDER BY pinned DESC, updated_at DESC LIMIT 12",
            (project_key,),
        ).fetchall()
    if not rows:
        return None
    items = [row_to_dict(r) for r in rows]
    by_time = sorted(items, key=lambda x: str(x.get("updated_at", "")), reverse=True)
    return next((it for it in by_time if is_handoff_item(it)), by_time[0])


def build_workspace_radar(root_dir: str | Path, db_path: Path | None = None) -> dict[str, Any]:
    """Tạo bản đồ Radar toàn bộ dự án con trong thư mục mẹ (nhánh Git, tệp dirty và ký ức)."""
    root = project_root(root_dir)
    projects = discover_workspace_projects(root)
    mem_stats = _load_memory_stats(db_path) if projects else {}

    records: list[dict[str, Any]] = []
    for proj in projects:
        rel = proj.relative_to(root).as_posix()
        git_meta = git_head_summary(proj)
        pkey, _ = project_identity(proj)
        stat = mem_stats.get(pkey, {})
        records.append({
            "name": proj.name,
            "rel_path": rel,
            "is_git": git_meta["is_git"],
            "branch": git_meta["branch"],
            "commit": git_meta["commit"],
            "dirty_count": int(git_meta["dirty_count"]),
            "active_memories": int(stat.get("active_count") or 0),
            "last_memory_at": str(stat.get("last_updated") or ""),
        })

    records.sort(
        key=lambda r: (
            0 if r["dirty_count"] > 0 else 1,
            0 if r["active_memories"] > 0 else 1,
            r["last_memory_at"],
            r["rel_path"],
        )
    )
    # Đưa bản ghi có `last_memory_at` mới hơn lên trên cùng nhóm
    dirty_items = sorted([r for r in records if r["dirty_count"] > 0], key=lambda r: (r["last_memory_at"], r["rel_path"]), reverse=True)
    clean_mem = sorted([r for r in records if r["dirty_count"] == 0 and r["active_memories"] > 0], key=lambda r: (r["last_memory_at"], r["rel_path"]), reverse=True)
    other_items = [r for r in records if r["dirty_count"] == 0 and r["active_memories"] == 0]
    ordered = [*dirty_items, *clean_mem, *other_items]

    lines = [
        f"## Không gian đa dự án `{root.name}` ({len(ordered)} dự án con)",
        "| Dự án | Nhánh Git | Dirty | Ký ức |",
        "| :--- | :--- | ---: | ---: |",
    ]
    for r in ordered:
        git_col = f"{r['branch']}@{r['commit']}" if r["is_git"] else "chưa Git"
        lines.append(f"| `{r['rel_path']}` | `{git_col}` | {r['dirty_count']} | {r['active_memories']} |")
    lines.append("\nGợi ý: chạy `tk.py map --root <du_an_con>` để xem AST PageRank chi tiết từng dự án.")
    radar_text = "\n".join(lines)
    return {
        "ok": True,
        "mode": "umbrella",
        "root": str(root),
        "project_count": len(ordered),
        "dirty_projects": [r["rel_path"] for r in dirty_items],
        "projects": ordered,
        "radar_text": radar_text,
    }


def format_umbrella_brief(
    root_dir: str | Path,
    max_projects: int = 4,
    max_chars: int = 1250,
    db_path: Path | None = None,
) -> str:
    """Tự động tổng hợp trạng thái của các dự án con gần nhất khi anh mở thẳng thư mục mẹ `AI_Workspace`."""
    root = Path(root_dir).expanduser().resolve()
    projects = discover_workspace_projects(root)
    if not projects:
        return ""
    mem_stats = _load_memory_stats(db_path)

    ranked: list[tuple[str, str, Path, int]] = []
    for proj in projects:
        pkey, pname = project_identity(proj)
        stat = mem_stats.get(pkey)
        if not stat or int(stat.get("active_count") or 0) <= 0:
            continue
        ranked.append((str(stat.get("last_updated") or ""), pkey, proj, int(stat["active_count"])))
    if not ranked:
        return ""

    ranked.sort(key=lambda x: x[0], reverse=True)
    lines = [f"[Tổng hợp ký ức không gian `{root.name}` ({len(ranked)} dự án có dữ liệu)]:"]
    used = len(lines[0])
    for _, pkey, proj, active_cnt in ranked[:max_projects]:
        item = _latest_project_highlight(pkey, db_path=db_path)
        if item is None:
            continue
        rel = proj.relative_to(root).as_posix()
        clip_len = max(120, (max_chars - used) // max(1, min(max_projects, len(ranked)) - len(lines) + 1) - 50)
        entry = f"- [`{rel}` | {active_cnt} mục] {item['title']}: {smart_clip(str(item['body']), min(230, clip_len))}"
        if used + len(entry) + 1 > max_chars and len(lines) > 1:
            break
        lines.append(entry)
        used += len(entry) + 1
    return "\n".join(lines) if len(lines) > 1 else ""
