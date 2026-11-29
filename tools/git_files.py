"""Tiện ích duyệt tệp dự án tôn trọng `.gitignore`, phạm vi Git (`--changed`) và phát hiện kho con đa dự án."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

try:
    from .path_safety import is_link, is_sensitive, source_file
except ImportError:
    from path_safety import is_link, is_sensitive, source_file

DEFAULT_SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git", ".venv", "venv", "env", "node_modules", "dist", "build", "out", ".vite",
        ".next", ".nuxt", ".svelte-kit", ".turbo", ".parcel-cache", "coverage", "target",
        "release", "bin", "obj", ".pio", "__pycache__", ".pytest_cache", ".mypy_cache",
        ".ruff_cache", ".runs", ".agent-runs", ".workspace-rollout", ".agents", ".audit",
        ".upgrade-backups", ".sync-backups", "vendor", "artifacts",
    }
)


def _run_git(root: Path, args: list[str], timeout: float = 5.0) -> subprocess.CompletedProcess[bytes] | None:
    """Chạy lệnh Git an toàn không sửa trạng thái kho; trả `None` nếu thiếu Git hoặc quá thời gian."""
    if not (root / ".git").exists():
        return None
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _filter_paths(root: Path, rel_candidates: list[str], skip_dirs: frozenset[str]) -> list[Path]:
    """Chuẩn hóa danh sách đường dẫn tương đối thành `Path` thực tế, loại bỏ symlink và thư mục rác."""
    found: list[Path] = []
    seen: set[str] = set()
    for raw in rel_candidates:
        clean = raw.replace("\\", "/")
        if not clean or clean in seen:
            continue
        seen.add(clean)
        parts = tuple(p for p in clean.split("/") if p and p != ".")
        if any(part.casefold() in skip_dirs for part in parts):
            continue
        try:
            found.append(source_file(root, clean))
        except (OSError, ValueError):
            continue
    found.sort()
    return found


def _git_changed_rels(root: Path, base_ref: str) -> list[str] | None:
    """Lấy đường dẫn tương đối các tệp mới/đang sửa so với `base_ref` trong một kho Git."""
    untracked = _run_git(root, ["ls-files", "--others", "--exclude-standard", "-z"])
    if untracked is None or untracked.returncode != 0:
        return None
    rels = [p.decode("utf-8", errors="replace") for p in untracked.stdout.split(b"\x00") if p]
    diff_head = _run_git(root, ["diff", "--name-only", "--diff-filter=ACMRTUXB", "-z", base_ref])
    if diff_head is not None and diff_head.returncode == 0:
        rels.extend(p.decode("utf-8", errors="replace") for p in diff_head.stdout.split(b"\x00") if p)
        return rels
    for sub_args in (["diff", "--cached", "--name-only", "-z"], ["diff", "--name-only", "-z"]):
        res = _run_git(root, sub_args)
        if res is not None and res.returncode == 0:
            rels.extend(p.decode("utf-8", errors="replace") for p in res.stdout.split(b"\x00") if p)
    return rels


def list_project_files(
    root: Path,
    changed_only: bool = False,
    base_ref: str = "HEAD",
    extra_skip_dirs: set[str] | None = None,
) -> list[Path]:
    """Liệt kê tệp dự án siêu tốc qua `git ls-files` hoặc `os.walk` cắt nhánh sớm."""
    resolved = root.expanduser().resolve()
    skip_dirs = frozenset(p.casefold() for p in DEFAULT_SKIP_DIRS | frozenset(extra_skip_dirs or set()))

    if changed_only:
        rels = _git_changed_rels(resolved, base_ref)
        if rels is not None:
            return _filter_paths(resolved, rels, skip_dirs)

    ls_proc = _run_git(resolved, ["ls-files", "--cached", "--others", "--exclude-standard", "-z"])
    if ls_proc is not None and ls_proc.returncode == 0:
        rels = [p.decode("utf-8", errors="replace") for p in ls_proc.stdout.split(b"\x00") if p]
        return _filter_paths(resolved, rels, skip_dirs)

    walked: list[Path] = []
    for dirpath, dirs, filenames in os.walk(resolved, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d.casefold() not in skip_dirs and not is_link(Path(dirpath, d)) and not is_sensitive(Path(d)))
        base_dir = Path(dirpath)
        for fname in sorted(filenames):
            fpath = base_dir / fname
            try:
                if not is_link(fpath) and not is_sensitive(fpath) and fpath.is_file():
                    walked.append(fpath)
            except OSError:
                continue
    return walked


def git_head_summary(root: Path) -> dict[str, Any]:
    """Đọc nhanh nhánh hiện tại, mã commit rút gọn và số tệp dở dang để gắn vào bản bàn giao."""
    resolved = root.expanduser().resolve()
    status_proc = _run_git(resolved, ["status", "--porcelain", "-b"], timeout=3.0)
    if status_proc is None or status_proc.returncode != 0:
        return {"is_git": False, "branch": "", "commit": "", "dirty_count": 0}

    lines = status_proc.stdout.decode("utf-8", errors="replace").splitlines()
    branch = "HEAD"
    if lines and lines[0].startswith("## "):
        head_info = lines[0][3:].strip()
        for prefix in ("No commits yet on ", "Initial commit on "):
            head_info = head_info.removeprefix(prefix)
        branch = head_info.split("...", 1)[0].split(" ", 1)[0].strip()
    dirty_count = sum(1 for ln in lines[1:] if ln.strip())

    sha_proc = _run_git(resolved, ["rev-parse", "--short", "HEAD"], timeout=2.0)
    commit = (
        sha_proc.stdout.decode("utf-8", errors="replace").strip()
        if sha_proc is not None and sha_proc.returncode == 0 else "unborn"
    )
    return {"is_git": True, "branch": branch, "commit": commit, "dirty_count": dirty_count}


def _is_candidate_dir(path: Path) -> bool:
    """Kiểm tra thư mục con hợp lệ để quét làm dự án độc lập (tránh thư mục ẩn và symlink)."""
    return path.is_dir() and not is_link(path) and not path.name.startswith(".") and path.name.casefold() not in DEFAULT_SKIP_DIRS


def discover_subrepos(root: Path) -> list[Path]:
    """Tìm các kho Git con ở độ sâu 1–2 khi `root` là thư mục mẹ không phải kho Git."""
    resolved = root.expanduser().resolve()
    if not resolved.is_dir() or (resolved / ".git").exists():
        return []
    found: list[Path] = []
    for child in sorted(resolved.iterdir()):
        if not _is_candidate_dir(child):
            continue
        if (child / ".git").exists():
            found.append(child)
            continue
        for grand in sorted(child.iterdir()):
            if _is_candidate_dir(grand) and (grand / ".git").exists():
                found.append(grand)
    return found


def _looks_like_project(folder: Path) -> bool:
    """Nhận diện thư mục dự án độc lập kể cả khi chưa khởi tạo Git (như `fo4-soi-cau`)."""
    if (folder / ".git").exists():
        return True
    if any((folder / marker).is_file() for marker in ("pyproject.toml", "package.json")):
        return True
    return (folder / "README.md").is_file() and ((folder / "requirements.txt").is_file() or (folder / "src").is_dir())


def discover_workspace_projects(root: Path) -> list[Path]:
    """Liệt kê toàn bộ dự án con (có `.git` hoặc cấu trúc dự án chuẩn) ở độ sâu 1–2 trong không gian mẹ."""
    resolved = root.expanduser().resolve()
    if not resolved.is_dir() or (resolved / ".git").exists():
        return []
    found: list[Path] = []
    for child in sorted(resolved.iterdir()):
        if not _is_candidate_dir(child):
            continue
        if _looks_like_project(child):
            found.append(child)
            continue
        for grand in sorted(child.iterdir()):
            if _is_candidate_dir(grand) and _looks_like_project(grand):
                found.append(grand)
    return found
