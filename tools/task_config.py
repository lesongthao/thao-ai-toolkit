"""Kiểm hợp đồng trước khi gọi agent hoặc chạy lệnh."""
from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from .agent_exchange import safe_file
    from .common import inside, reject_symlinks
except ImportError:
    from agent_exchange import safe_file
    from common import inside, reject_symlinks

PROTECTED = {".git", ".codex", ".gemini", ".ssh", ".aws", ".venv", "node_modules", ".runs"}


def relative_path(value: str) -> str:
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("Đường dẫn phải tương đối, dùng dấu /")
    clean = value.rstrip("/")
    path = PurePosixPath(clean)
    if path.is_absolute() or ".." in path.parts or clean == "." or str(path) != clean:
        raise ValueError("Đường dẫn ngoài phạm vi")
    if any(p.casefold() in PROTECTED or p.casefold().startswith(".env") for p in path.parts):
        raise ValueError("Không cho phép sửa đường dẫn được bảo vệ")
    if path.suffix.lower() in {".key", ".pem", ".p12", ".pfx"} or path.name.lower() == "auth.json":
        raise ValueError("Không cho phép sửa tệp riêng tư")
    return value


def allowed(path: str, entries: list[str]) -> bool:
    path = path.casefold()
    return any(path == entry.casefold() or
               (entry.endswith("/") and path.startswith(entry.casefold())) for entry in entries)


def load_task(root: Path, config_path: str) -> dict[str, Any]:
    data = json.loads(safe_file(root, config_path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Task cần schema_version=1")
    if not isinstance(data.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", data["id"]):
        raise ValueError("Task id không hợp lệ")
    safe_file(root, data.get("task", ""))
    if "profile" in data:
        safe_file(root, data["profile"])
    paths = data.get("write_paths")
    if not isinstance(paths, list) or not paths:
        raise ValueError("Task cần write_paths không rỗng")
    for path in paths:
        relative_path(path)
    if allowed(config_path, paths) or allowed(data["task"], paths):
        raise ValueError("Không cho task sửa hợp đồng hoặc yêu cầu đang chạy")
    if not isinstance(data.get("checks"), list) or not data["checks"]:
        raise ValueError("Task cần ít nhất một lệnh kiểm tra")
    check_cwd = data.get("check_cwd", ".")
    if check_cwd != ".":
        relative_path(check_cwd)
    directory = root / check_cwd
    reject_symlinks(directory)
    if not inside(directory.resolve(), root.resolve()) or not directory.is_dir():
        raise ValueError("check_cwd phải là thư mục tồn tại bên trong project.")
    data["check_cwd"] = directory.relative_to(root).as_posix()
    for argv in data["checks"]:
        if not isinstance(argv, list) or not argv or not all(
            isinstance(v, str) and v and "\x00" not in v for v in argv
        ):
            raise ValueError("Check phải là danh sách argv, không phải chuỗi shell")
        if argv[0] not in {"python", "py", "node", "npm", "npx", "pytest", "ruff"}:
            raise ValueError("Executable check chưa được hỗ trợ")
    for key, default, low, high in (("max_rounds", 2, 1, 3), ("timeout", 120, 30, 600)):
        value = data.get(key, default)
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"{key} phải trong {low}..{high}")
        data[key] = value
    return data
