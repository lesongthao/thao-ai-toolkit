"""Các tiện ích kiểm tra chỉ dùng thư viện chuẩn Python."""

import hashlib
import re
import sys
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+['\"][^\n]*?['\"])?\s*\)")
IMAGE = re.compile(r"!\[[^\]\n]*\]\(\s*(<[^>]+>|[^\s)]+)\s*\)")
PROTECTED = {".git", ".codex", ".gemini", ".ssh", ".aws", ".venv", "node_modules", ".runs"}


def relative_path(value: str) -> str:
    """Kiểm tra đường dẫn tương đối an toàn, không chứa ký tự thoát thư mục hoặc tệp bí mật."""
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


def configure_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inside(path: Path, boundary: Path) -> bool:
    return path == boundary or boundary in path.parents


def reject_symlinks(path: Path) -> None:
    """Từ chối symlink/junction trên chính đường dẫn và các thư mục cha."""
    for part in (path, *path.parents):
        junction = getattr(part, "is_junction", lambda: False)()
        if part.is_symlink() or junction:
            raise ValueError(f"Không chấp nhận symlink/junction: {part}")


def local_links(text: str) -> Iterator[str]:
    """Chỉ đọc inline Markdown link/image; không giả làm parser Markdown đầy đủ."""
    for match in (*LINK.finditer(text), *IMAGE.finditer(text)):
        target = match.group(1).strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme == "file":
            yield unquote(target[5:].split("#", 1)[0])
            continue
        if len(parsed.scheme) == 1 and target[1:2] == ":":
            yield unquote(target.split("#", 1)[0])
            continue
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        yield unquote(parsed.path)
    # Các bảng skill thường dùng code span thay vì Markdown link.
    for target in re.findall(r"`((?:references|scripts|assets)/[^`\n]+)`", text):
        yield unquote(target)


def check_links(path: Path, boundary: Path) -> list[str]:
    errors = []
    for link in local_links(path.read_text(encoding="utf-8-sig")):
        target = path.parent / link
        try:
            reject_symlinks(target)
            resolved = target.resolve()
            if not inside(resolved, boundary.resolve()):
                errors.append(f"{path}: link thoát thư mục cho phép: {link}")
            elif not resolved.exists():
                errors.append(f"{path}: link không tồn tại: {link}")
        except (OSError, ValueError) as exc:
            errors.append(f"{path}: {exc}")
    return errors


def skill_metadata(path: Path) -> dict[str, str]:
    """Đọc subset YAML name/description, không cần cài PyYAML."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: thiếu YAML frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise ValueError(f"{path}: frontmatter chưa đóng") from exc
    result = {}
    for i in range(1, end):
        line = lines[i]
        match = re.match(r"^(name|description):\s*(.*?)\s*$", line)
        if not match:
            continue
        key, value = match.groups()
        if key in result:
            raise ValueError(f"{path}: khóa {key} bị lặp")
        if value in ("|", ">", "|-", ">-", "|+", ">+"):
            parts = []
            for follow in lines[i + 1:end]:
                if follow and not follow[0].isspace():
                    break
                parts.append(follow.strip())
            value = " ".join(parts)
        result[key] = value.strip("\"'")
    for key in ("name", "description"):
        if not result.get(key, "").strip():
            raise ValueError(f"{path}: thiếu {key}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", result["name"]):
        raise ValueError(f"{path}: name không hợp lệ")
    if result["name"] != path.parent.name:
        raise ValueError(f"{path}: name khác tên thư mục")
    return result
