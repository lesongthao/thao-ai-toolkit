"""Tiện ích tìm và chuẩn hóa lệnh thực thi CLI an toàn trên Windows (không qua shell)."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


def antigravity_fallback() -> Path | None:
    """Tìm đường dẫn thực thi `agy.exe` nếu terminal chưa kịp nạp biến môi trường PATH."""
    candidates: list[Path] = []
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(Path(local) / "agy" / "bin" / "agy.exe")
    try:
        home = Path.home()
    except RuntimeError:
        home = None
    if home is not None:
        candidates.extend(
            [
                home / "AppData" / "Local" / "agy" / "bin" / "agy.exe",
                home / ".gemini" / "bin" / "agy.exe",
                home / ".local" / "bin" / "agy.exe",
                home / ".local" / "bin" / "agy",
            ]
        )
    return next((path for path in candidates if path.is_file()), None)


def resolve_argv(command: list[str]) -> list[str]:
    """Chuẩn hóa danh sách đối số để không để cmd.exe diễn giải prompt hay ký tự đặc biệt."""
    if not command or any(not isinstance(arg, str) or "\0" in arg for arg in command):
        raise ValueError("Lệnh phải là danh sách đối số chuỗi hợp lệ.")
    found = shutil.which(command[0])
    if found is None and Path(command[0]).is_file():
        found = str(Path(command[0]).resolve())
    if found is None:
        raise ValueError(f"Không tìm thấy executable: {command[0]}")
    executable = Path(found)
    if executable.suffix.lower() not in {".cmd", ".bat", ".ps1"}:
        return [str(executable), *command[1:]]
    scripts = {
        "codex": executable.parent / "node_modules/@openai/codex/bin/codex.js",
        "npm": executable.parent / "node_modules/npm/bin/npm-cli.js",
        "npx": executable.parent / "node_modules/npm/bin/npx-cli.js",
    }
    script = scripts.get(executable.stem.lower())
    adjacent = executable.parent / "node.exe"
    node = str(adjacent) if adjacent.is_file() else shutil.which("node.exe") or shutil.which("node")
    if script is not None and script.is_file() and node:
        return [node, str(script), *command[1:]]
    raise ValueError(
        f"Không chạy shell wrapper {executable.name}; cần native executable hoặc Node entrypoint."
    )
