"""Đồng bộ kỹ năng lõi, manifest, hook ký ức phân tầng/đa dự án và MCP 2.1 sang plugin `thao-vibe-coding`."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from .common import configure_output
except ImportError:
    from common import configure_output

TOOLKIT_VERSION = "2.4.0"


def _build_hooks_config(toolkit_root: Path) -> dict[str, object]:
    """Tạo cấu hình hook `SessionStart` tự nạp tóm tắt phân tầng SQLite FTS5 đầu phiên."""
    hook_script = toolkit_root.resolve() / "tools" / "memory_hook.py"
    exe = sys.executable
    if " " not in exe and " " not in str(hook_script):
        cmd = f"{exe} -X utf8 -B {hook_script}"
    else:
        cmd = f'""{exe}" -X utf8 -B "{hook_script}""' if sys.platform == "win32" else f'"{exe}" -X utf8 -B "{hook_script}"'
    return {
        "toolkit-memory-recall": {
            "SessionStart": [{"type": "command", "command": cmd, "timeout": 5}]
        }
    }


def _register_mcp(toolkit_root: Path, remove: bool = False) -> dict[str, str]:
    """Đăng ký (hoặc gỡ) máy chủ MCP siêu nhẹ `toolkit-memory` cho Antigravity và Codex."""
    results: dict[str, str] = {}
    root_str = str(toolkit_root.resolve())
    for cli_name in ("agy", "codex"):
        exe = shutil.which(cli_name) or shutil.which(f"{cli_name}.exe") or shutil.which(f"{cli_name}.cmd")
        if not exe:
            results[cli_name] = "skipped (not installed)"
            continue
        subprocess.run([exe, "mcp", "remove", "toolkit-memory"], capture_output=True, text=True, check=False)
        if remove:
            results[cli_name] = "removed"
            continue
        if cli_name == "agy":
            cmd = [exe, "mcp", "add", "--env", f"PYTHONPATH={root_str}", "toolkit-memory", "--", sys.executable, "-X", "utf8", "-B", "-m", "tools.toolkit_mcp"]
        else:
            cmd = [exe, "mcp", "add", "toolkit-memory", "--env", f"PYTHONPATH={root_str}", "--", sys.executable, "-X", "utf8", "-B", "-m", "tools.toolkit_mcp"]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        results[cli_name] = "registered" if proc.returncode == 0 else f"error ({proc.returncode})"
    return results


def _write_plugin_metadata(plugin_dir: Path, toolkit_root: Path, skill_count: int) -> None:
    """Cập nhật `plugin.json` và `hooks.json` chuẩn hóa cho phiên bản `2.1.0`."""
    manifest_path = plugin_dir / "plugin.json"
    manifest: dict[str, object] = {}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            manifest = {}
    manifest.update(
        {
            "name": "thao-vibe-coding",
            "displayName": f"Thao AI Toolkit {TOOLKIT_VERSION} (PageRank Repo-Map + Tiered Memory + Umbrella Hub)",
            "version": TOOLKIT_VERSION,
            "description": (
                f"Bộ {skill_count} kỹ năng thực chiến, bộ nhớ phân tầng SQLite FTS5 tự tổng hợp đa dự án, "
                "bản đồ PageRank Repo-Map và cổng kiểm tra Git 400/600 dòng cho Lê Sông Thao."
            ),
            "suggestedPrompts": [
                "Chạy tk.py ws nếu mở thư mục tổng AI_Workspace hoặc tk.py map trong từng dự án con",
                "Kiểm tra nhanh tệp vừa sửa bằng tk.py check --changed (chuẩn 400/600 dòng, hàm <=60L)",
                "Lưu bàn giao phiên kèm nhánh/commit Git tự động bằng tk.py handoff",
            ],
        }
    )
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (plugin_dir / "hooks.json").write_text(json.dumps(_build_hooks_config(toolkit_root), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sync_plugin(toolkit_root: Path, plugin_dir: Path, apply: bool = False, with_mcp: bool = False) -> dict[str, object]:
    """Sao chép sạch 12 kỹ năng lõi, cập nhật `plugin.json` và `hooks.json` vào plugin Antigravity."""
    src_skills = toolkit_root / "skills"
    if not src_skills.is_dir():
        raise FileNotFoundError(f"Không tìm thấy thư mục kỹ năng: {src_skills}")

    skill_names = sorted(e.name for e in src_skills.iterdir() if e.is_dir() and (e / "SKILL.md").is_file())
    if not apply:
        return {"applied": False, "version": TOOLKIT_VERSION, "skill_count": len(skill_names), "target": str(plugin_dir), "with_mcp": with_mcp}

    dst_skills, dst_rules = plugin_dir / "skills", plugin_dir / "rules"
    plugin_dir.mkdir(parents=True, exist_ok=True)
    dst_skills.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src_skills, dst_skills, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
    valid_names = set(skill_names)
    for stale in dst_skills.iterdir():
        if stale.is_dir() and stale.name not in valid_names:
            shutil.rmtree(stale, ignore_errors=True)

    _write_plugin_metadata(plugin_dir, toolkit_root, len(skill_names))
    dst_rules.mkdir(parents=True, exist_ok=True)
    mcp_status = _register_mcp(toolkit_root) if with_mcp else {}
    return {"applied": True, "version": TOOLKIT_VERSION, "skill_count": len(skill_names), "target": str(plugin_dir), "hooks_installed": True, "mcp": mcp_status}


def main() -> int:
    """Điểm vào dòng lệnh đồng bộ plugin `thao-vibe-coding` và đăng ký MCP tùy chọn."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plugin-dir", type=Path, default=Path.home() / ".gemini" / "config" / "plugins" / "thao-vibe-coding")
    parser.add_argument("--apply", action="store_true", help="Thực thi ghi tệp thật vào thư mục plugin.")
    parser.add_argument("--with-mcp", action="store_true", help="Đăng ký thêm MCP server `toolkit-memory` cho agy và codex.")
    args = parser.parse_args()
    res = sync_plugin(args.root.resolve(), args.plugin_dir.resolve(), apply=args.apply, with_mcp=args.with_mcp)
    print(json.dumps(res, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
