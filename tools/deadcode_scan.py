"""Quét chỉ-đọc phát hiện mã nguồn mồ côi (`orphan`), tệp vá tạm/handoff thừa (`clutter`) và gói cài thừa (`unused_deps`)."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

try:
    from .git_files import discover_subrepos, list_project_files
    from .repo_graph import CODE_EXTS, MAX_FILE_BYTES, analyze_file, is_sensitive
    from .path_safety import is_link
except ImportError:
    from git_files import discover_subrepos, list_project_files
    from repo_graph import CODE_EXTS, MAX_FILE_BYTES, analyze_file, is_sensitive
    from path_safety import is_link

MODULE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs"}
CANDIDATE_ROOTS = {"src", "app", "lib", "packages"}
SKIP_ORPHAN_PARTS = {"tests", "test", "__tests__", "scripts", "tools", "migrations", "alembic", "examples", "docs", "benchmarks"}
ENTRYPOINT_STEMS = {
    "__init__", "__main__", "main", "app", "index", "cli", "server", "wsgi", "asgi",
    "conftest", "setup", "preload", "renderer", "worker", "background", "manage", "config", "settings", "routes", "router",
}
CLUTTER_FILE_RE = re.compile(
    r"(?:\.(?:patch|orig|bak|old)$|(?:^|/)(?:v\d+[-_](?:hotfix|transform)[^/]*|[^/]*[-_]transform\.(?:mjs|js|ts)$))",
    re.IGNORECASE,
)
HANDOFF_FILE_RE = re.compile(r"^handoff[_-].*\.md$", re.IGNORECASE)
REQ_NAME_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")

PY_IMPORT_ALIASES: dict[str, str] = {
    "scikit-learn": "sklearn",
    "opencv-python": "cv2",
    "opencv-python-headless": "cv2",
    "opencv-contrib-python": "cv2",
    "pillow": "PIL",
    "pyyaml": "yaml",
    "beautifulsoup4": "bs4",
    "python-dotenv": "dotenv",
    "pyjwt": "jwt",
    "pydantic-settings": "pydantic_settings",
}
IMPLICIT_PACKAGES = {
    "pip", "setuptools", "wheel", "uvicorn", "gunicorn", "python-multipart", "ruff", "pytest",
    "mypy", "typescript", "vite", "electron", "tailwindcss", "postcss", "autoprefixer", "tsx",
    "vitest", "playwright", "lucide-react", "react-dom",
}


def _norm_py_pkg(spec: str) -> tuple[str, str] | None:
    """Chuẩn hóa dòng khai báo gói Python thành `(tên_gói, tên_import)`."""
    clean = spec.split("#", 1)[0].strip()
    if not clean or clean.startswith(("-", "git+", "http:", "https:")):
        return None
    m = REQ_NAME_RE.match(clean)
    if not m:
        return None
    pkg = m.group(1).lower().replace("_", "-")
    if pkg in IMPLICIT_PACKAGES:
        return None
    alias = PY_IMPORT_ALIASES.get(pkg, pkg.replace("-", "_"))
    return pkg, alias


def _declared_dependencies(repo: Path) -> list[tuple[str, str, str]]:
    """Đọc danh sách gói phụ thuộc chính từ `pyproject.toml`, `requirements.txt` và `package.json`."""
    declared: list[tuple[str, str, str]] = []
    pyproj = repo / "pyproject.toml"
    if pyproj.is_file() and not is_link(pyproj):
        try:
            data = tomllib.loads(pyproj.read_text(encoding="utf-8-sig", errors="replace"))
            project = data.get("project", {})
            deps = project.get("dependencies", []) if isinstance(project, dict) else []
            for raw in deps if isinstance(deps, list) else []:
                parsed = _norm_py_pkg(str(raw))
                if parsed:
                    declared.append(("pyproject.toml", parsed[0], parsed[1]))
        except (OSError, tomllib.TOMLDecodeError):
            pass

    req_txt = repo / "requirements.txt"
    if req_txt.is_file() and not is_link(req_txt):
        try:
            for line in req_txt.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                parsed = _norm_py_pkg(line)
                if parsed:
                    declared.append(("requirements.txt", parsed[0], parsed[1]))
        except OSError:
            pass

    pkg_json = repo / "package.json"
    if pkg_json.is_file() and not is_link(pkg_json):
        try:
            pdata = json.loads(pkg_json.read_text(encoding="utf-8-sig", errors="replace"))
            deps = pdata.get("dependencies", {}) if isinstance(pdata, dict) else {}
            if isinstance(deps, dict):
                for name in deps:
                    low = str(name).strip()
                    if low.startswith(("@types/", "@electron-forge/")) or low in IMPLICIT_PACKAGES:
                        continue
                    declared.append(("package.json", low, low))
        except (OSError, ValueError):
            pass
    return declared


def _collect_repo_references(repo: Path, files: list[Path]) -> tuple[set[str], str]:
    """Thu thập toàn bộ chuỗi import, tên module được tham chiếu và văn bản mã nguồn để đối chiếu."""
    ref_tokens: set[str] = set()
    chunks: list[str] = []
    text_exts = CODE_EXTS | {".html", ".json", ".toml", ".yaml", ".yml", ".md"}
    manifest_names = {"pyproject.toml", "requirements.txt", "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "uv.lock"}
    for fp in files:
        ext = fp.suffix.lower()
        if ext not in text_exts or is_sensitive(fp):
            continue
        try:
            if fp.stat().st_size > MAX_FILE_BYTES:
                continue
            txt = fp.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        if ext != ".md" and fp.name.lower() not in manifest_names:
            chunks.append(txt)
        if ext in CODE_EXTS:
            _, _, imps, _ = analyze_file(fp)
            src_dir = fp.relative_to(repo).parent.as_posix()
            for imp in imps:
                clean = re.sub(r"^(?:\.\./|\./)+", "", imp.strip()).replace("\\", "/")
                if not clean:
                    continue
                ref_tokens.update({clean, clean.split("/")[-1], f"src/{clean}"})
                if imp.startswith(".") and src_dir != ".":
                    resolved_rel = Path(src_dir, imp).as_posix()
                    ref_tokens.add(re.sub(r"^(?:\./)+", "", resolved_rel))
        for str_hit in re.findall(r"""['"]([A-Za-z0-9_./-]{3,80}\.(?:py|ts|tsx|js|mjs))['"]""", txt):
            no_ext = str_hit.rsplit(".", 1)[0]
            ref_tokens.update({no_ext, Path(no_ext).name})
    return ref_tokens, "\n".join(chunks)


def _scan_single_repo(repo: Path, prefix: str = "") -> dict[str, list[str]]:
    """Phân tích 1 kho dự án để tìm tệp rác vá tạm, handoff trùng, module mồ côi và gói thừa."""
    files = list_project_files(repo)
    clutter: list[str] = []
    handoffs: list[tuple[float, str]] = []
    for fp in files:
        rel = fp.relative_to(repo).as_posix()
        tag = f"{prefix}{rel}" if prefix else rel
        if CLUTTER_FILE_RE.search(rel):
            clutter.append(tag)
        elif HANDOFF_FILE_RE.match(fp.name):
            try:
                handoffs.append((fp.stat().st_mtime, tag))
            except OSError:
                pass
    if len(handoffs) >= 2:
        handoffs.sort(reverse=True)
        clutter.extend(tag for _, tag in handoffs[1:])

    ref_tokens, combined_code = _collect_repo_references(repo, files)
    orphans: list[str] = []
    for fp in files:
        ext = fp.suffix.lower()
        if ext not in MODULE_EXTS or fp.name.endswith((".d.ts", ".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")) or fp.name.startswith("test_"):
            continue
        rel = fp.relative_to(repo).as_posix()
        parts = fp.relative_to(repo).parts
        if parts[0] not in CANDIDATE_ROOTS or any(p in SKIP_ORPHAN_PARTS for p in parts):
            continue
        stem = fp.stem
        no_ext = rel.rsplit(".", 1)[0]
        if stem in ENTRYPOINT_STEMS:
            continue
        if stem not in ref_tokens and no_ext not in ref_tokens:
            orphans.append(f"{prefix}{rel}" if prefix else rel)

    unused: list[str] = []
    for manifest_name, pkg_name, alias in _declared_dependencies(repo):
        pat = re.compile(re.escape(alias) if "/" in alias or "-" in alias else rf"\b{re.escape(alias)}\b", re.IGNORECASE)
        if not pat.search(combined_code):
            loc = f"{prefix}{manifest_name}" if prefix else manifest_name
            unused.append(f"{loc}: {pkg_name}")
    return {"clutter_files": sorted(set(clutter)), "orphan_files": sorted(orphans), "unused_deps": sorted(set(unused))}


def scan_deadcode(root_dir: str | Path) -> dict[str, Any]:
    """Quét chỉ-đọc trên kho đơn lẻ hoặc toàn bộ kho con của không gian mẹ `AI_Workspace`."""
    root = Path(root_dir).expanduser().resolve()
    subrepos = discover_subrepos(root)
    targets = [(sub, f"{sub.relative_to(root).as_posix()}/") for sub in subrepos] if len(subrepos) >= 2 else [(root, "")]
    clutter_all: list[str] = []
    orphans_all: list[str] = []
    unused_all: list[str] = []
    for repo, pref in targets:
        res = _scan_single_repo(repo, prefix=pref)
        clutter_all.extend(res["clutter_files"])
        orphans_all.extend(res["orphan_files"])
        unused_all.extend(res["unused_deps"])
    return {
        "ok": True,
        "clutter_files": clutter_all,
        "orphan_files": orphans_all,
        "unused_deps": unused_all,
        "total_signals": len(clutter_all) + len(orphans_all) + len(unused_all),
    }
