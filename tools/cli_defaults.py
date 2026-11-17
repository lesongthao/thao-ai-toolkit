"""Cấu hình model của toolkit và cách gọi executable an toàn trên Windows."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil

DEFAULTS_PATH = Path(__file__).resolve().parents[1] / "agent-defaults.json"
KEYS = {"codex_model", "codex_reasoning_effort", "antigravity_model", "antigravity_effort"}


def load_defaults() -> dict[str, str]:
    """Luôn đọc cấu hình ở toolkit, không lấy cấu hình model từ project đích."""
    data = json.loads(DEFAULTS_PATH.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not KEYS.issubset(data):
        raise ValueError("agent-defaults.json của toolkit thiếu cấu hình model/reasoning.")
    if any(not isinstance(data[key], str) or not data[key].strip() for key in KEYS):
        raise ValueError("Model và reasoning phải là chuỗi không rỗng.")
    for key in ("codex_reasoning_effort", "antigravity_effort"):
        if data[key] not in {"low", "medium", "high", "xhigh", "max"}:
            raise ValueError(f"Mức reasoning không hợp lệ: {key}")
    return {key: data[key] for key in sorted(KEYS)}


def antigravity_fallback() -> Path | None:
    """Nhận ra CLI vừa cài dù PATH của terminal hiện tại chưa cập nhật."""
    candidates = []
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(Path(local) / "agy" / "bin" / "agy.exe")
    try:
        home = Path.home()
    except RuntimeError:
        home = None
    if home is not None:
        candidates.extend([
            home / "AppData" / "Local" / "agy" / "bin" / "agy.exe",
            home / ".gemini" / "bin" / "agy.exe",
            home / ".local" / "bin" / "agy.exe",
            home / ".local" / "bin" / "agy",
        ])
    return next((path for path in candidates if path.is_file()), None)


def resolve_argv(command: list[str]) -> list[str]:
    """Không để cmd.exe diễn giải prompt hoặc argv do người dùng cung cấp."""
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
