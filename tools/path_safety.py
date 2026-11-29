"""Ranh giới đọc mã nguồn: đường dẫn Windows, tệp riêng tư và liên kết thư mục."""

from __future__ import annotations

from pathlib import Path

PRIVATE_DIRS = frozenset({".git", ".ssh", ".aws", ".azure", ".gnupg", ".codex", ".gemini"})
PRIVATE_NAMES = frozenset({"auth.json", "credentials", "credentials.json", "id_rsa", "id_ed25519", "id_dsa", "id_ecdsa"})
PRIVATE_EXTS = frozenset({".pem", ".key", ".p12", ".pfx"})


def is_sensitive(path: Path) -> bool:
    """Nhận diện đường dẫn riêng tư bằng tên, không mở nội dung tệp."""
    return (
        any(p.casefold() in PRIVATE_DIRS or p.casefold().startswith(".env") for p in path.parts)
        or path.name.casefold() in PRIVATE_NAMES
        or path.suffix.casefold() in PRIVATE_EXTS
    )


def is_link(path: Path) -> bool:
    """Nhận diện cả symlink và junction Windows mà không theo đích liên kết."""
    return path.is_symlink() or path.is_junction()


def project_root(value: str | Path) -> Path:
    """Chuẩn hóa thư mục dự án có thật, báo lỗi sớm nếu đường dẫn sai."""
    root = Path(value).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Thư mục dự án không tồn tại: {root}")
    return root


def source_file(root: Path, relative: str) -> Path:
    """Chặn thoát phạm vi và liên kết trước resolve; hỗ trợ cả hai dấu phân cách."""
    raw = Path(relative.replace("\\", "/"))
    if raw.is_absolute() and raw.is_relative_to(root):
        raw = raw.relative_to(root)
    if raw.is_absolute() or raw.drive or ".." in raw.parts or any(":" in part for part in raw.parts):
        raise ValueError(f"Đường dẫn ngoài phạm vi: {relative}")
    target = root / raw
    if is_sensitive(raw):
        raise ValueError(f"Từ chối đường dẫn riêng tư: {relative}")
    current = root
    for part in raw.parts:
        current = current / part
        if is_link(current):
            raise ValueError(f"Không chấp nhận symlink/junction: {relative}")
    resolved = target.resolve()
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError(f"Đường dẫn tệp không hợp lệ: {relative}")
    return resolved
