"""Đồng bộ skill có manifest; mặc định chỉ xem trước, không xóa tệp."""

import argparse
import json
import os
import tempfile
from pathlib import Path, PurePosixPath

try:
    from .common import (
        check_links,
        configure_output,
        inside,
        reject_symlinks,
        sha256,
        skill_metadata,
    )
except ImportError:
    from common import (
        check_links,
        configure_output,
        inside,
        reject_symlinks,
        sha256,
        skill_metadata,
    )

MANIFEST = ".thao-skills-manifest.json"


def safe_relative(value: str) -> bool:
    path = PurePosixPath(value)
    return bool(value) and not path.is_absolute() and ".." not in path.parts \
        and "\\" not in value and ":" not in value and str(path) == value


def load_manifest(target: Path) -> dict:
    path = target / MANIFEST
    reject_symlinks(path)
    if not path.exists():
        return {"schema_version": 1, "skills": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1 \
            or not isinstance(data.get("skills"), dict):
        raise ValueError("Manifest không đúng schema; không ghi thay đổi")
    for name, files in data["skills"].items():
        if not safe_relative(name) or "/" in name or not isinstance(files, dict):
            raise ValueError("Manifest có tên skill không hợp lệ")
        for relative, digest in files.items():
            if not safe_relative(relative) or not isinstance(digest, str) \
                    or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("Manifest có đường dẫn hoặc SHA256 không hợp lệ")
    return data


def source_snapshot(source: Path, selected: set[str] | None = None) -> dict[str, dict[str, bytes]]:
    if not source.is_dir():
        raise ValueError(f"Không có thư mục nguồn: {source}")
    reject_symlinks(source)
    snapshot = {}
    for folder in sorted(source.iterdir()):
        reject_symlinks(folder)
        if not folder.is_dir():
            continue
        if selected is not None and folder.name not in selected:
            continue
        metadata = folder / "SKILL.md"
        if not metadata.is_file():
            raise ValueError(f"Thiếu {metadata}")
        reject_symlinks(metadata)
        name = skill_metadata(metadata)["name"]
        files = {}
        for path in sorted(folder.rglob("*")):
            rel_parts = path.relative_to(folder).parts
            if "__pycache__" in rel_parts or path.suffix.lower() in {".pyc", ".pyo"}:
                continue
            reject_symlinks(path)
            if not inside(path.resolve(), folder.resolve()):
                raise ValueError(f"Nguồn thoát thư mục skill: {path}")
            if path.is_dir():
                continue
            if not path.is_file():
                raise ValueError(f"Nguồn không phải tệp thông thường: {path}")
            relative = path.relative_to(folder).as_posix()
            if not safe_relative(relative):
                raise ValueError(f"Đường dẫn nguồn không hợp lệ: {path}")
            if path.suffix.lower() == ".md":
                errors = check_links(path, folder)
                if errors:
                    raise ValueError("; ".join(errors))
            files[relative] = path.read_bytes()
        snapshot[name] = files
    if not snapshot:
        raise ValueError("Không có skill để đồng bộ")
    return snapshot


def prepare(root: Path, target: Path, selected: set[str] | None = None
            ) -> tuple[list[tuple[Path, bytes]], dict, list[dict[str, str]]]:
    root, target = root.absolute(), target.absolute()
    source = root / "skills"
    reject_symlinks(source)
    reject_symlinks(target)
    source_real, target_real = source.resolve(), target.resolve()
    if inside(source_real, target_real) or inside(target_real, source_real):
        raise ValueError("Thư mục nguồn và đích không được trùng hoặc lồng nhau")
    if target.exists() and not target.is_dir():
        raise ValueError("Đích phải là thư mục")
    snapshot = source_snapshot(source, selected)
    manifest = load_manifest(target)
    changes, actions = [], []
    for name, files in snapshot.items():
        folder = target / name
        reject_symlinks(folder)
        managed = manifest["skills"].get(name)
        if folder.exists() and managed is None:
            raise ValueError(f"Đụng skill không được manifest quản lý: {folder}")
        if folder.exists() and not folder.is_dir():
            raise ValueError(f"Đích skill không phải thư mục: {folder}")
        old = managed or {}
        # Kiểm tra cả tệp cũ không còn trong nguồn; tuyệt đối không prune.
        for relative, expected in old.items():
            path = folder / relative
            reject_symlinks(path)
            if not path.is_file() or sha256(path.read_bytes()) != expected:
                raise ValueError(f"Skill đích đã được sửa/xóa cục bộ: {path}")
        merged = dict(old)
        for relative, data in files.items():
            path = folder / relative
            reject_symlinks(path)
            digest = sha256(data)
            if path.exists() and relative not in old:
                raise ValueError(f"Đụng tệp không được manifest quản lý: {path}")
            if path.exists() and not path.is_file():
                raise ValueError(f"Đích không phải tệp: {path}")
            if not path.exists() or digest != old.get(relative):
                action = "update" if path.exists() else "create"
                changes.append((path, data))
                actions.append({"action": action, "path": str(path)})
            merged[relative] = digest
        manifest["skills"][name] = merged
    content = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    manifest_path = target / MANIFEST
    if not manifest_path.is_file() or manifest_path.read_bytes() != content:
        changes.append((manifest_path, content))
        actions.append({"action": "manifest", "path": str(manifest_path)})
    return changes, manifest, actions


def apply_changes(changes: list[tuple[Path, bytes]]) -> None:
    """Stage trước, rồi thay từng tệp nguyên tử; không phải transaction nhiều tệp."""
    staged = []
    originals = {}
    replaced = []
    try:
        for destination, data in changes:
            destination.parent.mkdir(parents=True, exist_ok=True)
            reject_symlinks(destination)
            originals[destination] = destination.read_bytes() if destination.exists() else None
            fd, temp_name = tempfile.mkstemp(prefix=".thao-sync-", dir=destination.parent)
            temp_path = Path(temp_name)
            staged.append((temp_path, destination))
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
        for temporary, destination in staged:
            reject_symlinks(destination)
            os.replace(temporary, destination)
            replaced.append(destination)
    except OSError:
        # Khôi phục lỗi có thể bắt được; không cam kết chống mất điện giữa nhiều tệp.
        for destination in reversed(replaced):
            original = originals[destination]
            if original is None:
                destination.unlink(missing_ok=True)
            else:
                destination.write_bytes(original)
        raise
    finally:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)


def sync(root: Path, target: Path, apply: bool = False,
         selected: set[str] | None = None) -> dict:
    changes, manifest, actions = prepare(root, target, selected)
    if apply:
        target.mkdir(parents=True, exist_ok=True)
        lock = target / ".thao-sync.lock"
        reject_symlinks(lock)
        try:
            handle = lock.open("x", encoding="utf-8")
        except FileExistsError as exc:
            raise ValueError("Có lượt sync khác hoặc khóa cũ; kiểm tra trước khi chạy lại") from exc
        try:
            with handle:
                handle.write(str(os.getpid()))
                handle.flush()
                changes, manifest, actions = prepare(root, target, selected)
                apply_changes(changes)
        finally:
            lock.unlink(missing_ok=True)
    return {
        "ok": True,
        "mode": "apply" if apply else "dry-run",
        "target": str(target.absolute()),
        "managed_skills": sorted(manifest["skills"]),
        "actions": actions,
        "files_changed": len(changes) if apply else 0,
    }


def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--target-dir", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--pack", action="append", help="Chọn gói; có thể lặp, luôn kèm core")
    args = parser.parse_args()
    try:
        try:
            from .packs import select_skills
        except ImportError:
            from packs import select_skills
        result = sync(args.root, args.target_dir, args.apply, select_skills(args.root, args.pack))
    except (OSError, ValueError) as exc:
        result = {"ok": False, "error": str(exc), "mode": "apply" if args.apply else "dry-run"}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif result["ok"]:
        print(f"{result['mode']}: {len(result['actions'])} thao tác dự kiến/đã thực hiện")
        for action in result["actions"]:
            print(f"{action['action']}: {action['path']}")
    else:
        print(f"DỪNG: {result['error']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
