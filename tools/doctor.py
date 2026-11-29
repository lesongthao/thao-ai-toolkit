"""Chẩn đoán môi trường, độ toàn vẹn SQLite FTS5, đồng bộ plugin và tính hợp lệ của `hooks.json`."""

from __future__ import annotations

import argparse
import contextlib
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from .cli_utils import antigravity_fallback, resolve_argv
    from .common import configure_output
    from .memory_store import default_db_path
except ImportError:
    from cli_utils import antigravity_fallback, resolve_argv
    from common import configure_output
    from memory_store import default_db_path

FLAT_HOOK_EVENTS = {"SessionStart", "PreInvocation", "PostInvocation"}
MATCHER_HOOK_EVENTS = {"PreToolUse", "PostToolUse", "Stop", "UserPromptSubmit"}
KNOWN_HOOK_EVENTS = FLAT_HOOK_EVENTS | MATCHER_HOOK_EVENTS


def locate(*names: str) -> str | None:
    """Tìm đường dẫn thực thi đầu tiên có trong `PATH`."""
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    return None


def version(name: str, path: str | None) -> dict[str, Any]:
    """Đo phiên bản thực thi qua `--version` với giới hạn thời gian an toàn."""
    if not path:
        return {"tool": name, "found": False}
    try:
        command = resolve_argv([path, "--version"])
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=15, stdin=subprocess.DEVNULL, check=False,
        )
        lines = (result.stdout or result.stderr).strip().splitlines()
        output = lines[0][:300] if lines else "(không có phiên bản trả về)"
        return {"tool": name, "found": True, "path": path, "exit_code": result.returncode, "version": output}
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"tool": name, "found": True, "path": path, "error": type(exc).__name__}


def validate_hooks_file(path: Path) -> list[str]:
    """Kiểm tra cú pháp và cấu trúc `hooks.json` để bắt lỗi lồng sai `PreInvocation` vs `PreToolUse`."""
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [f"{path}: lỗi đọc JSON ({exc})"]
    if not isinstance(data, dict):
        return [f"{path}: gốc JSON phải là object"]

    issues: list[str] = []
    event_dicts: list[dict[str, Any]] = []
    if any(k in KNOWN_HOOK_EVENTS for k in data):
        event_dicts.append(data)
    if isinstance(data.get("hooks"), dict):
        event_dicts.append(data["hooks"])
    for key, val in data.items():
        if key != "hooks" and key not in KNOWN_HOOK_EVENTS and isinstance(val, dict):
            event_dicts.append(val)

    for ev_map in event_dicts:
        for ev_name, handlers in ev_map.items():
            if ev_name not in KNOWN_HOOK_EVENTS:
                continue
            if not isinstance(handlers, list):
                issues.append(f"{path} [{ev_name}]: giá trị phải là danh sách mảng [...]")
                continue
            for idx, item in enumerate(handlers):
                if not isinstance(item, dict):
                    issues.append(f"{path} [{ev_name}#{idx}]: phần tử phải là object")
                    continue
                if ev_name in FLAT_HOOK_EVENTS and "hooks" in item and "command" not in item:
                    issues.append(
                        f"{path} [{ev_name}#{idx}]: sự kiện {ev_name} yêu cầu object phẳng có khóa 'command' "
                        "(không bọc trong 'hooks' như PreToolUse)"
                    )
                elif "hooks" in item and isinstance(item["hooks"], list):
                    for sub_i, sub in enumerate(item["hooks"]):
                        if not isinstance(sub, dict) or not str(sub.get("command", "")).strip():
                            issues.append(f"{path} [{ev_name}#{idx}.hooks#{sub_i}]: thiếu khóa 'command' hợp lệ")
                elif not str(item.get("command", "")).strip():
                    issues.append(f"{path} [{ev_name}#{idx}]: thiếu khóa 'command' hợp lệ")
    return issues


def _check_memory_db(db_path: Path | None = None) -> dict[str, Any]:
    """Kiểm tra hỗ trợ FTS5 của SQLite và độ toàn vẹn tệp `memory.db` mà không ghi bẩn dữ liệu."""
    target = db_path or default_db_path()
    try:
        with contextlib.closing(sqlite3.connect(":memory:")) as mem:
            mem.execute("CREATE VIRTUAL TABLE t USING fts5(x)")
    except sqlite3.Error as exc:
        return {"ok": False, "path": str(target), "error": f"Thiếu SQLite FTS5: {exc}"}

    if not target.is_file():
        return {"ok": True, "path": str(target), "exists": False, "rows": 0}
    try:
        with contextlib.closing(sqlite3.connect(target.resolve().as_uri() + "?mode=ro", uri=True, timeout=3.0)) as conn:
            quick = conn.execute("PRAGMA quick_check").fetchone()
            status_txt = str(quick[0]) if quick else "unknown"
            total = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            cols = {r[1] for r in conn.execute("PRAGMA table_info(memories)").fetchall()}
            active = (
                conn.execute("SELECT COUNT(*) FROM memories WHERE status='active'").fetchone()[0]
                if "status" in cols else total
            )
            return {"ok": status_txt == "ok", "path": str(target), "exists": True, "rows": total, "active_rows": active}
    except sqlite3.Error as exc:
        return {"ok": False, "path": str(target), "error": str(exc)}


def doctor(workspace: Path | None = None) -> dict[str, Any]:
    """Chạy chẩn đoán tổng thể CLI, SQLite FTS5, đồng bộ plugin và cấu hình hooks."""
    agy = locate("agy.exe", "agy") or (str(antigravity_fallback()) if antigravity_fallback() else None)
    paths = {
        "python": sys.executable,
        "git": locate("git.exe", "git"),
        "node": locate("node.exe", "node"),
        "codex": locate("codex.cmd", "codex.exe", "codex"),
        "agy": agy,
    }
    tools_res = [version(name, path) for name, path in paths.items()]
    mem_health = _check_memory_db()

    toolkit_root = Path(__file__).resolve().parents[1]
    plugin_dir = Path.home() / ".gemini" / "config" / "plugins" / "thao-vibe-coding"
    hook_targets = [plugin_dir / "hooks.json"]
    if workspace is not None:
        ws = workspace.expanduser().resolve()
        hook_targets.extend([ws / ".agents" / "hooks.json", ws / ".codex" / "hooks.json"])
    hook_warnings: list[str] = []
    for hp in hook_targets:
        hook_warnings.extend(validate_hooks_file(hp))

    src_skills = sorted(p.name for p in (toolkit_root / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    dst_skills = (
        sorted(p.name for p in (plugin_dir / "skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
        if (plugin_dir / "skills").is_dir() else []
    )
    plugin_synced = src_skills == dst_skills
    if dst_skills and not plugin_synced:
        hook_warnings.append("Plugin `thao-vibe-coding` lệch danh sách skill so với `2_Toolkit`; hãy chạy `sync_vibe_plugin.py --apply`.")

    tools_ok = all(item.get("exit_code") == 0 for item in tools_res)
    return {
        "ok": tools_ok and bool(mem_health.get("ok", False)),
        "tools": tools_res,
        "memory_db": mem_health,
        "plugin_synced": plugin_synced,
        "warnings": hook_warnings,
        "scope": "Kiểm CLI --version, SQLite FTS5/memory.db, đồng bộ plugin và cú pháp hooks.json (không gọi mạng).",
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh chẩn đoán sức khỏe bộ công cụ và không gian làm việc."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=None, help="Thư mục dự án cần kiểm tra thêm hooks.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result = doctor(workspace=args.workspace)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result["tools"]:
            status = item.get("version", item.get("error", "Chưa tìm thấy"))
            print(f"{item['tool']}: {status}")
        mdb = result["memory_db"]
        print(f"memory_db: {'OK' if mdb.get('ok') else 'LỖI'} ({mdb.get('active_rows', mdb.get('rows', 0))} bản ghi hiệu lực)")
        print(f"plugin_synced: {'ĐỒNG BỘ' if result['plugin_synced'] else 'CẦN CẬP NHẬT'}")
        for w in result["warnings"]:
            print(f"[CẢNH BÁO] {w}")
        print(result["scope"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
