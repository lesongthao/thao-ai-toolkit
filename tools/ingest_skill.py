"""Công cụ nạp kỹ năng tự động từ kho GitHub hoặc tài liệu kỹ thuật vào Thao AI Toolkit.

File này làm nhiệm vụ:
- Chuẩn hóa tài liệu kỹ thuật thành file tham chiếu (reference) tiếng Việt ngắn gọn (< 4 trang).
- Tự động lưu vào thư mục skills/<tên-nhóm>/references/<tên-file>.md.
- Tự động cập nhật bảng mục lục trong SKILL.md tương ứng.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def sanitize_filename(name: str) -> str:
    """Chuyển đổi tiêu đề thành tên file an toàn (kebab-case).

    Args:
        name: Tiêu đề hoặc tên kỹ năng thô.

    Returns:
        Chuỗi ký tự dạng kebab-case viết thường, chỉ gồm a-z, 0-9 và dấu gạch nối.
    """
    clean = re.sub(r"[^\w\s-]", "", name.lower())
    return re.sub(r"[-\s]+", "-", clean).strip("-")


def format_reference_content(
    title: str,
    source_url: str,
    summary: str,
    best_practices: list[str],
    common_pitfalls: list[str],
    code_example: str,
) -> str:
    """Tạo nội dung file tham chiếu chuẩn hóa theo nguyên lý Progressive Disclosure.

    Args:
        title: Tiêu đề của tài liệu tham chiếu.
        source_url: Đường dẫn nguồn (GitHub repo hoặc tài liệu tham khảo).
        summary: Tóm tắt 2-3 câu về công dụng thực tế.
        best_practices: Danh sách các quy chuẩn thực hành tốt nhất.
        common_pitfalls: Danh sách các lỗi sai phổ biến và cách phòng tránh.
        code_example: Khối code mẫu chuẩn hóa có chú thích tiếng Việt.

    Returns:
        Văn bản Markdown hoàn chỉnh.
    """
    practices_md = "\n".join(f"- {item}" for item in best_practices)
    pitfalls_md = "\n".join(f"- ⚠️ **Lỗi:** {item}" for item in common_pitfalls)

    return f"""# {title}

> Nguồn tham chiếu: [{source_url}]({source_url})
> Ngày cập nhật: 2026-11-16 | Chuẩn hóa cho: Thao AI Toolkit Enterprise

## 1. Tổng Quan & Mục Tiêu Kỹ Thuật
{summary}

## 2. Quy Chuẩn Thực Hành Tốt Nhất (Best Practices)
{practices_md}

## 3. Các Lỗi Phổ Biến & Cách Khắc Phục (Common Pitfalls)
{pitfalls_md}

## 4. Mẫu Cấu Trúc / Code Mẫu Chuẩn (Reference Implementation)
```python
{code_example.strip()}
```
"""


def update_skill_manifest(
    skill_dir: Path,
    ref_filename: str,
    ref_title: str,
    ref_description: str,
) -> bool:
    """Cập nhật bảng mục lục references trong file SKILL.md.

    Args:
        skill_dir: Thư mục chứa kỹ năng (skills/<tên-nhóm>).
        ref_filename: Tên file tham chiếu vừa tạo (ví dụ: my-ref.md).
        ref_title: Tiêu đề hiển thị.
        ref_description: Mô tả ngắn gọn 1 câu.

    Returns:
        True nếu cập nhật thành công, False nếu thất bại.
    """
    skill_md_path = skill_dir / "SKILL.md"
    if not skill_md_path.exists():
        print(f"Lỗi: Không tìm thấy file {skill_md_path}", file=sys.stderr)
        return False

    content = skill_md_path.read_text(encoding="utf-8")
    ref_entry = f"| `references/{ref_filename}` | {ref_title} — {ref_description} |"

    # Kiểm tra xem file đã có trong bảng chưa
    if f"references/{ref_filename}" in content:
        print(f"Tham chiếu {ref_filename} đã tồn tại trong SKILL.md")
        return True

    # Tìm bảng mục lục references để chèn thêm dòng
    if "## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)" in content:
        pattern = r"(\| File Tham Chiếu \|.*?\n\|:---\|:---\|\n)"
        match = re.search(pattern, content)
        if match:
            header_end = match.end()
            new_content = content[:header_end] + ref_entry + "\n" + content[header_end:]
            skill_md_path.write_text(new_content, encoding="utf-8")
            print(f"Đã cập nhật mục lục SKILL.md tại {skill_md_path}")
            return True

    # Nếu không tìm thấy bảng mẫu, nối vào cuối file
    updated_content = content + f"\n\n### Bổ sung tham chiếu mới:\n{ref_entry}\n"
    skill_md_path.write_text(updated_content, encoding="utf-8")
    return True


def ingest_reference(
    root_dir: Path,
    skill_name: str,
    title: str,
    source_url: str,
    summary: str,
    best_practices: list[str],
    common_pitfalls: list[str],
    code_example: str,
) -> Path | None:
    """Ghi file tham chiếu mới vào bộ kỹ năng và đồng bộ mục lục.

    Args:
        root_dir: Thư mục gốc của toolkit.
        skill_name: Tên nhóm kỹ năng (ví dụ: super-ai-agentic-rag).
        title: Tiêu đề kỹ năng.
        source_url: Đường dẫn nguồn.
        summary: Tóm tắt nội dung.
        best_practices: Danh sách best practices.
        common_pitfalls: Danh sách lỗi thường gặp.
        code_example: Mã nguồn ví dụ.

    Returns:
        Đường dẫn file tham chiếu vừa tạo, hoặc None nếu thất bại.
    """
    skill_dir = root_dir / "skills" / skill_name
    if not skill_dir.exists():
        print(f"Lỗi: Thư mục kỹ năng không tồn tại: {skill_dir}", file=sys.stderr)
        return None

    refs_dir = skill_dir / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{sanitize_filename(title)}.md"
    file_path = refs_dir / filename

    content = format_reference_content(
        title=title,
        source_url=source_url,
        summary=summary,
        best_practices=best_practices,
        common_pitfalls=common_pitfalls,
        code_example=code_example,
    )

    file_path.write_text(content, encoding="utf-8")
    print(f"Đã tạo file tham chiếu mới: {file_path}")

    update_skill_manifest(
        skill_dir=skill_dir,
        ref_filename=filename,
        ref_title=title,
        ref_description=summary[:80] + "...",
    )

    return file_path


def main() -> int:
    """Hàm chạy dòng lệnh chính."""
    parser = argparse.ArgumentParser(description="Nạp kỹ năng tham chiếu vào Thao AI Toolkit")
    parser.add_argument("--root", type=str, default=".", help="Đường dẫn thư mục gốc toolkit")
    parser.add_argument("--skill", type=str, required=True, help="Tên nhóm kỹ năng (vd: super-ai-agentic-rag)")
    parser.add_argument("--title", type=str, required=True, help="Tiêu đề kỹ năng cần thêm")
    parser.add_argument("--source", type=str, default="https://github.com", help="Đường dẫn GitHub nguồn")
    parser.add_argument("--summary", type=str, required=True, help="Tóm tắt công dụng tiếng Việt")

    args = parser.parse_args()
    root_path = Path(args.root).resolve()

    result = ingest_reference(
        root_dir=root_path,
        skill_name=args.skill,
        title=args.title,
        source_url=args.source,
        summary=args.summary,
        best_practices=["Tuân thủ nguyên lý Progressive Disclosure", "File ngắn gọn dưới 300 dòng"],
        common_pitfalls=["Tràn context window do nạp toàn bộ tài liệu cùng lúc"],
        code_example="# Mẫu cấu hình tham chiếu mặc định\npass",
    )

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
