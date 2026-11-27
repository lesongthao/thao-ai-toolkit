"""Hook Antigravity `SessionStart`: tự nạp tóm tắt ký ức phân tầng từ SQLite FTS5 lúc mở phiên."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

try:
    from .memory_store import format_session_brief
except ImportError:
    from memory_store import format_session_brief


def build_session_start_response(payload: dict[str, Any], db_path: Path | None = None) -> dict[str, Any]:
    """Đọc `workspacePaths` / `cwd` từ hook stdin và tạo `injectSteps` giàu tín hiệu nếu có ký ức dự án."""
    candidates: list[str] = []
    raw_ws = payload.get("workspacePaths")
    if isinstance(raw_ws, list):
        candidates.extend(str(item) for item in raw_ws if isinstance(item, str) and item.strip())
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        candidates.append(cwd)

    briefs: list[str] = []
    seen_dirs: set[str] = set()
    for raw_dir in candidates:
        p = Path(raw_dir).expanduser()
        if not p.is_dir():
            continue
        key = str(p.resolve()).lower()
        if key in seen_dirs:
            continue
        seen_dirs.add(key)
        brief = format_session_brief(p, limit=6, max_chars=1150, db_path=db_path)
        if brief:
            briefs.append(brief)
        if len("\n\n".join(briefs)) >= 1300:
            break

    if not briefs:
        return {}
    message = "\n\n".join(briefs)[:1400]
    return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}


def main() -> int:
    """Điểm vào hook `SessionStart`: đọc JSON stdin, luôn xuất JSON hợp lệ và thoát 0."""
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        raw = sys.stdin.read().strip()
        payload = json.loads(raw) if raw else {}
        if not isinstance(payload, dict):
            payload = {}
        out = build_session_start_response(payload)
    except (OSError, ValueError, sqlite3.Error):
        out = {}
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
