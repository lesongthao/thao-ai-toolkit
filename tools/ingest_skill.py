"""Tạo reference từ nội dung được cung cấp; không tự tải hoặc kiểm nguồn."""
from __future__ import annotations

import argparse
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .common import configure_output, reject_symlinks, skill_metadata
    from .sync_skills import apply_changes
except ImportError:
    from common import configure_output, reject_symlinks, skill_metadata
    from sync_skills import apply_changes


def sanitize_filename(name: str) -> str:
    value = re.sub(r"[-\s_]+", "-", re.sub(r"[^\w\s-]", "", name.lower())).strip("-")
    reserved = {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(10)],
                *[f"LPT{i}" for i in range(10)]}
    if not value or len(value) > 100 or value.upper() in reserved:
        raise ValueError("Tiêu đề tạo tên tệp rỗng, quá dài hoặc dành riêng trên Windows")
    return value


def format_reference_content(title: str, source_url: str, summary: str,
                             best_practices: list[str], common_pitfalls: list[str],
                             code_example: str) -> str:
    parsed = urlsplit(source_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("URL phải là HTTPS và không chứa thông tin đăng nhập")
    if any(c in source_url for c in "\r\n()<>") or any(c in title for c in "\r\n"):
        raise ValueError("Tiêu đề/URL chứa ký tự không hợp lệ")
    fence = chr(96) * 3
    if fence in code_example:
        raise ValueError("Code mẫu không được đóng khối Markdown")
    today = datetime.now(UTC).date().isoformat()
    practices = "\n".join(f"- {v}" for v in best_practices)
    pitfalls = "\n".join(f"- {v}" for v in common_pitfalls)
    return (f"# {title}\n\n> Trạng thái: chưa kiểm chứng.\n"
            f"> Nguồn được cung cấp: [{source_url}]({source_url})\n"
            f"> Biên soạn: {today}; chưa xác nhận giấy phép/revision.\n\n"
            f"## Mục tiêu\n{summary}\n\n## Thực hành\n{practices}\n\n"
            f"## Giới hạn\n{pitfalls}\n\n## Ví dụ minh họa\n"
            f"{fence}python\n{code_example.strip()}\n{fence}\n")


def ingest_reference(root_dir: Path, skill_name: str, title: str, source_url: str,
                     summary: str, best_practices: list[str], common_pitfalls: list[str],
                     code_example: str, *, apply: bool = False) -> Path:
    root = root_dir.absolute()
    reject_symlinks(root)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill_name):
        raise ValueError("Tên skill không được chứa đường dẫn")
    skill = root / "skills" / skill_name
    reject_symlinks(skill)
    entry = skill / "SKILL.md"
    reject_symlinks(entry)
    if not entry.is_file() or not skill.resolve().is_relative_to(root.resolve()):
        raise ValueError("Skill phải tồn tại và có SKILL.md")
    skill_metadata(entry)
    path = skill / "references" / f"{sanitize_filename(title)}.md"
    reject_symlinks(path)
    if path.exists():
        raise ValueError("Từ chối ghi đè reference đã tồn tại")
    body = format_reference_content(
        title, source_url, summary, best_practices, common_pitfalls, code_example)
    label = title.replace("[", "").replace("]", "").replace("|", "-")
    current = entry.read_text(encoding="utf-8-sig")
    updated = current + f"\n- [{label}](references/{path.name}) — chưa kiểm chứng.\n"
    if apply:
        apply_changes([(path, body.encode("utf-8")), (entry, updated.encode("utf-8"))])
    return path


def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    for name in ("skill", "title", "source", "summary"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        path = ingest_reference(args.root, args.skill, args.title, args.source, args.summary,
                                [], [], "# Ví dụ cần được kiểm tra.", apply=args.apply)
        print(f"{'Đã ghi' if args.apply else 'Xem trước, chưa ghi'}: {path}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"DỪNG: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
