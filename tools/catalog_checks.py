"""Kiểm gói, chỉ mục tham khảo và hồ sơ; không xác minh nguồn live."""
from __future__ import annotations
import json
from pathlib import Path
try:
    from .task_config import relative_path
except ImportError:
    from task_config import relative_path


def check_catalogs(root: Path) -> list[str]:
    errors: list[str] = []
    try:
        path = root / "packs.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("schema_version") != 1 or not isinstance(data.get("packs"), dict):
                raise ValueError("packs.json sai schema")
            if not data["packs"].get("core"):
                raise ValueError("Thiếu gói core")
            for pack, members in data["packs"].items():
                if not isinstance(members, list) or not all(isinstance(n, str) for n in members):
                    raise ValueError(f"Gói sai định dạng: {pack}")
                for name in members:
                    relative_path(name)
                    if "/" in name or not (root / "skills" / name / "SKILL.md").is_file():
                        errors.append(f"Gói {pack}: skill không tồn tại {name}")
        path = root / "reference-index.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("schema_version") != 1 or not isinstance(data.get("references"), list):
                raise ValueError("reference-index.json sai schema")
            paths: set[str] = set()
            for item in data["references"]:
                name = relative_path(item["path"])
                if name in paths:
                    errors.append(f"Reference lặp: {name}")
                paths.add(name)
                if item.get("status") not in {"needs_source", "needs_review", "tested"}:
                    errors.append(f"Reference sai trạng thái: {name}")
                if item.get("verified") is not False:
                    errors.append(f"Không tự công bố chứng nhận reference: {name}")
                if not (root / name).is_file():
                    errors.append(f"Reference thiếu: {name}")
            actual = {p.relative_to(root).as_posix()
                      for p in (root / "skills").glob("*/references/*.md")}
            if paths != actual:
                errors.append("Chỉ mục cũ; chạy refresh_reference_index.py --apply")
        for path in (root / "profiles").glob("*.json"):
            if path.name == "local.json":
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("schema_version") != 1 or data.get("mode") not in {"learn", "work"}:
                errors.append(f"Profile sai schema: {path.name}")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        errors.append(str(exc))
    return errors
