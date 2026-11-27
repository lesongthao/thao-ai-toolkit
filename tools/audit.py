"""Kiểm cấu trúc toolkit, không xác nhận skill đúng hoặc an toàn về hành vi."""

import argparse
import ast
import json
from datetime import date
from pathlib import Path

try:
    from .common import check_links, configure_output, inside, reject_symlinks, skill_metadata
except ImportError:
    from common import check_links, configure_output, inside, reject_symlinks, skill_metadata

SKIP_AUDIT_ROOTS = {".runs", ".agents", ".audit", ".ruff_cache", ".upgrade-backups"}
SKIP_AUDIT_PARTS = {".git", ".venv", "__pycache__", ".review", "node_modules", "dist"}


def _collect_skill_names(skill_root: Path, errors: list[str]) -> list[str]:
    """Quét và kiểm định metadata YAML cho toàn bộ thư mục kỹ năng trong `skills/`."""
    skills: list[str] = []
    if not skill_root.is_dir():
        raise ValueError("Thiếu thư mục skills/")
    reject_symlinks(skill_root)
    for folder in sorted(skill_root.iterdir()):
        reject_symlinks(folder)
        if not folder.is_dir():
            continue
        metadata = folder / "SKILL.md"
        if not metadata.is_file():
            errors.append(f"{folder}: thiếu SKILL.md")
            continue
        try:
            reject_symlinks(metadata)
            skills.append(skill_metadata(metadata)["name"])
        except (OSError, ValueError) as exc:
            errors.append(str(exc))
    if not skills:
        errors.append("Không tìm thấy skill hợp lệ")
    return skills


def _scan_repo_tree(root: Path, errors: list[str], warnings: list[str]) -> None:
    """Kiểm tra liên kết Markdown, cú pháp AST và giới hạn 400/600 dòng Python trên toàn kho."""
    for path in sorted(root.rglob("*")):
        parts = path.relative_to(root).parts
        if parts[0] in SKIP_AUDIT_ROOTS or any(part in SKIP_AUDIT_PARTS for part in parts):
            continue
        try:
            reject_symlinks(path)
            if not path.is_file():
                continue
            if path.suffix.lower() == ".md":
                errors.extend(check_links(path, root))
            elif path.suffix == ".py":
                content = path.read_text(encoding="utf-8-sig")
                line_count = len(content.splitlines())
                if "tests" not in parts:
                    if line_count > 600:
                        errors.append(f"{path}: vượt 600 dòng ({line_count})")
                    elif line_count > 400:
                        warnings.append(f"{path}: vượt ngưỡng khuyến nghị 400 dòng ({line_count})")
                ast.parse(content, filename=str(path))
        except (OSError, ValueError, SyntaxError) as exc:
            errors.append(str(exc))


def audit(root: Path) -> dict:
    """Thực thi kiểm toán cấu trúc kho kỹ năng, đường dẫn, nguồn tham chiếu và chuẩn Python."""
    root = root.absolute()
    errors: list[str] = []
    warnings: list[str] = []
    skills: list[str] = []
    try:
        reject_symlinks(root)
        skills = _collect_skill_names(root / "skills", errors)
        _scan_repo_tree(root, errors, warnings)
    except (OSError, ValueError) as exc:
        errors.append(str(exc))
    errors.extend(check_sources(root))
    try:
        from .catalog_checks import check_catalogs
    except ImportError:
        from catalog_checks import check_catalogs
    errors.extend(check_catalogs(root))
    return {
        "ok": not errors,
        "root": str(root),
        "skills": skills,
        "errors": errors,
        "warnings": warnings,
        "scope": "Cấu trúc, Markdown links và đường dẫn reference trong code span, Python, danh mục; "
                 "không đánh giá hành vi, độ an toàn hay hiệu quả của skill.",
    }


def check_sources(root: Path) -> list[str]:
    """Kiểm tra tính hợp lệ schema của tệp registry `sources.json`."""
    errors = []
    try:
        registry = root / "sources.json"
        reject_symlinks(registry)
        data = json.loads(registry.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or data.get("schema_version") != 1:
            raise ValueError("sources.json: schema_version phải là 1")
        if not isinstance(data.get("checked_on"), str):
            errors.append("sources.json: thiếu checked_on")
        else:
            try:
                date.fromisoformat(data["checked_on"])
            except ValueError:
                errors.append("sources.json: checked_on phải có định dạng YYYY-MM-DD")
        sources = data.get("sources")
        if not isinstance(sources, list) or not sources:
            raise ValueError("sources.json: sources phải là danh sách không rỗng")
        seen = set()
        for source in sources:
            if not isinstance(source, dict):
                errors.append("sources.json: mỗi source phải là object")
                continue
            for key in ("id", "title", "url", "kind", "license", "revision"):
                if not isinstance(source.get(key), str) or not source[key].strip():
                    errors.append(f"sources.json: thiếu {key} trong {source.get('id')}")
            source_id = source.get("id")
            if isinstance(source_id, str):
                if source_id in seen:
                    errors.append(f"sources.json: id bị lặp {source_id}")
                seen.add(source_id)
            if not str(source.get("url", "")).startswith("https://"):
                errors.append(f"sources.json: URL phải dùng https trong {source_id}")
            if "license_file" in source:
                value = source["license_file"]
                if not isinstance(value, str) or not value:
                    errors.append(f"sources.json: license_file sai trong {source_id}")
                    continue
                path = root / value
                reject_symlinks(path)
                if not inside(path.resolve(), root.resolve()) or not path.is_file():
                    errors.append(f"sources.json: license_file không tồn tại trong root: {value}")
    except (OSError, ValueError, TypeError) as exc:
        errors.append(str(exc))
    return errors


def main() -> int:
    """Điểm vào dòng lệnh kiểm toán cấu trúc kho kỹ năng."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit(args.root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Audit {'ĐẠT' if result['ok'] else 'CHƯA ĐẠT'}: {len(result['skills'])} skills")
        print(result["scope"])
        for error in result["errors"]:
            print(f"- {error}")
        for warning in result.get("warnings", []):
            print(f"- [Cảnh báo] {warning}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
