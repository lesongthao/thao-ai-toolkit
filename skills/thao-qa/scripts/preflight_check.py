"""Kiểm tra tiền bàn giao (Preflight Check) tôn trọng `.gitignore`, phạm vi Git (`--changed`) và chuẩn 400/600 dòng.

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python scripts/preflight_check.py --root <duong_dan_du_an> [--changed] [--max-lines 600] [--require-types] [--json]
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "__pycache__", "node_modules",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".runs", ".agent-runs",
    ".workspace-rollout", ".agents", ".audit", ".upgrade-backups", ".sync-backups",
    "vendor", "dist", "build", "out", ".vite", ".next", ".nuxt", ".turbo",
    ".parcel-cache", "coverage", "target", "release", "bin", "obj", ".pio", "artifacts",
}

GIT_HARD_LIMIT_BYTES = 100 * 1024 * 1024
GIT_WARN_BYTES = 50 * 1024 * 1024
STALE_PROOF_RE = re.compile(r"(?:failure|failed).*\.png$|\.tmp$", re.IGNORECASE)

SECRET_PATTERNS = (
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{24,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key_pem", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def _run_git(root: Path, args: list[str]) -> subprocess.CompletedProcess[bytes] | None:
    """G?i Git c? gi?i h?n th?i gian; b? ki?m tra ph? n?u Git kh?ng kh? d?ng."""
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def _safe_source(path: Path, root: Path) -> bool:
    """Ch?n n?i dung b? m?t v? li?n k?t; v?n cho ph?p ki?m tra t?n .env ri?ng."""
    private = {".git", ".ssh", ".aws", ".azure", ".gnupg", ".codex", ".gemini"}
    if not path.is_relative_to(root) or ".." in path.relative_to(root).parts:
        return False
    if any(p.casefold() in private or p.casefold().startswith(".env") for p in path.relative_to(root).parts):
        return False
    if path.name.casefold() in {"auth.json", "credentials.json", "credentials", "id_rsa", "id_ed25519"}:
        return False
    if path.suffix.casefold() in {".pem", ".key", ".p12", ".pfx"}:
        return False
    current = path
    while current != root:
        if current.is_symlink() or current.is_junction():
            return False
        current = current.parent
    return True


def _git_files(root: Path, changed_only: bool = False, base_ref: str = "HEAD") -> list[Path] | None:
    """Lấy danh sách tệp qua Git (tự loại bỏ mọi tệp bị chặn trong `.gitignore`); trả `None` nếu không phải kho Git."""
    if not (root / ".git").exists():
        return None
    try:
        rels: list[str] = []
        if changed_only:
            u_proc = subprocess.run(
                ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard", "-z"],
                capture_output=True, timeout=5, check=False,
            )
            if u_proc.returncode != 0:
                return None
            rels.extend(p.decode("utf-8", errors="replace") for p in u_proc.stdout.split(b"\x00") if p)
            d_proc = subprocess.run(
                ["git", "-C", str(root), "diff", "--name-only", "--diff-filter=ACMRTUXB", "-z", base_ref],
                capture_output=True, timeout=5, check=False,
            )
            if d_proc.returncode == 0:
                rels.extend(p.decode("utf-8", errors="replace") for p in d_proc.stdout.split(b"\x00") if p)
            else:
                for flag in (["diff", "--cached", "--name-only", "-z"], ["diff", "--name-only", "-z"]):
                    sub = subprocess.run(["git", "-C", str(root), *flag], capture_output=True, timeout=5, check=False)
                    if sub.returncode == 0:
                        rels.extend(p.decode("utf-8", errors="replace") for p in sub.stdout.split(b"\x00") if p)
        else:
            proc = subprocess.run(
                ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                capture_output=True, timeout=5, check=False,
            )
            if proc.returncode != 0:
                return None
            rels = [p.decode("utf-8", errors="replace") for p in proc.stdout.split(b"\x00") if p]
    except (OSError, subprocess.TimeoutExpired):
        return None

    return _filter_git_rels(root, rels)


def _filter_git_rels(root: Path, rels: list[str]) -> list[Path]:
    """Chuẩn hóa danh sách đường dẫn tương đối từ Git, bỏ thư mục đóng gói và symlink."""
    items: list[Path] = []
    seen: set[str] = set()
    for raw in rels:
        clean = raw.replace("\\", "/")
        if not clean or clean in seen:
            continue
        seen.add(clean)
        parts = tuple(p for p in clean.split("/") if p and p != ".")
        if any(part in SKIP_DIRS for part in parts):
            continue
        fp = root / Path(*parts)
        if fp.is_file() and not fp.is_symlink():
            items.append(fp)
    items.sort()
    return items


def iter_project_files(root: Path, changed_only: bool = False, base_ref: str = "HEAD") -> list[Path]:
    """Duyệt tệp dự án tôn trọng `.gitignore` và cắt nhánh sớm các thư mục bản dựng (`out/`, `.vite/`)."""
    git_list = _git_files(root, changed_only=changed_only, base_ref=base_ref)
    if git_list is not None:
        return git_list
    found: list[Path] = []
    for dirpath, dirs, filenames in os.walk(root, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not Path(dirpath, d).is_symlink() and not Path(dirpath, d).is_junction())
        base = Path(dirpath)
        for name in sorted(filenames):
            fp = base / name
            if fp.is_file() and not fp.is_symlink():
                found.append(fp)
    return found


def _iter_func_defs(tree: ast.Module) -> list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    """Thu thập danh sách hàm đỉnh và phương thức trực tiếp của class (tránh đếm trùng hàm lồng)."""
    items: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            items.append((node.name, node))
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    items.append((f"{node.name}.{child.name}", child))
    return items


def _inspect_python_ast(
    tree: ast.Module, rel: str, is_test_file: bool, require_types: bool, max_func_lines: int
) -> tuple[list[str], list[str]]:
    """Kiểm tra chú thích kiểu trả về và độ dài từng hàm Python (không phạt tệp kiểm thử)."""
    errors: list[str] = []
    warnings: list[str] = []
    missing_ret: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("__") and node.name.endswith("__"):
                continue
            if node.returns is None:
                missing_ret.append(f"{node.name}@L{node.lineno}")
    if missing_ret:
        msg = f"{rel}: hàm thiếu chú thích kiểu trả về ({', '.join(missing_ret[:5])})"
        (errors if require_types else warnings).append(msg)

    if not is_test_file and max_func_lines > 0:
        for qual_name, fn in _iter_func_defs(tree):
            span = (getattr(fn, "end_lineno", fn.lineno) or fn.lineno) - fn.lineno + 1
            if span > max_func_lines:
                warnings.append(f"{rel}: hàm vượt ngưỡng khuyến nghị {max_func_lines} dòng ({qual_name}@L{fn.lineno}={span}L)")
    return errors, warnings


def check_python_files(
    files: list[Path],
    root: Path,
    max_lines: int,
    require_types: bool,
    max_func_lines: int = 60,
) -> tuple[list[str], list[str]]:
    """Kiểm tra giới hạn 400/600 dòng, cú pháp AST, chú thích kiểu trả về và độ dài hàm Python."""
    errors: list[str] = []
    warnings: list[str] = []
    for path in files:
        if path.suffix != ".py":
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        line_count = len(text.splitlines())
        is_test_file = "tests" in path.relative_to(root).parts or path.name.startswith("test_")
        if not is_test_file:
            if line_count > max_lines:
                errors.append(f"{rel}: vượt giới hạn dòng ({line_count} > {max_lines})")
            elif max_lines > 400 and line_count > 400:
                warnings.append(f"{rel}: vượt ngưỡng khuyến nghị 400 dòng ({line_count}/{max_lines})")
        try:
            tree = ast.parse(text, filename=rel)
        except SyntaxError as exc:
            errors.append(f"{rel}:{exc.lineno}: lỗi cú pháp Python ({exc.msg})")
            continue
        ast_err, ast_warn = _inspect_python_ast(tree, rel, is_test_file, require_types, max_func_lines)
        errors.extend(ast_err)
        warnings.extend(ast_warn)
    return errors, warnings


def check_secrets_and_env(files: list[Path], root: Path) -> list[str]:
    """Phát hiện tệp `.env` lộ ra Git hoặc chuỗi khóa API nhạy cảm nằm trực tiếp trong mã nguồn."""
    errors: list[str] = []
    env_file = root / ".env"
    if env_file.is_file() and (root / ".git").exists():
        proc = _run_git(root, ["check-ignore", "-q", ".env"])
        if proc is not None and proc.returncode != 0:
            errors.append(".env tồn tại nhưng chưa được chặn trong .gitignore")

    scan_exts = {".py", ".js", ".ts", ".tsx", ".json", ".yaml", ".yml", ".toml", ".ini", ".cpp", ".h"}
    for path in files:
        if path.suffix.lower() not in scan_exts:
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: nghi ngờ chứa khóa nhạy cảm ({label})")
    return errors


def check_git_crlf_hash_drift(files: list[Path], root: Path) -> list[str]:
    """Phát hiện lệch byte CRLF/LF giữa ổ đĩa Windows và đối tượng Git HEAD cho tệp dữ liệu."""
    if not (root / ".git").exists():
        return []
    data_files = [p for p in files if p.suffix.lower() in {".jsonl", ".csv", ".tsv", ".yaml", ".yml"}]
    if not data_files:
        return []
    head_check = _run_git(root, ["rev-parse", "--verify", "HEAD"])
    if head_check is None or head_check.returncode != 0:
        return []

    warnings: list[str] = []
    for path in data_files:
        rel = path.relative_to(root).as_posix()
        show = _run_git(root, ["show", f"HEAD:{rel}"])
        if show is None or show.returncode != 0:
            continue
        disk_bytes = path.read_bytes()
        git_bytes = show.stdout
        if disk_bytes != git_bytes and disk_bytes.replace(b"\r\n", b"\n") == git_bytes:
            d_sha = hashlib.sha256(disk_bytes).hexdigest()[:8]
            g_sha = hashlib.sha256(git_bytes).hexdigest()[:8]
            warnings.append(
                f"{rel}: lệch CRLF/LF giữa đĩa ({d_sha}) và Git HEAD ({g_sha}); thêm '* text=auto eol=lf' vào .gitattributes"
            )
    return warnings


def check_ts_line_limits(files: list[Path], root: Path, max_lines: int) -> tuple[list[str], list[str]]:
    """Kiểm tra ngưỡng khuyến nghị 400 và chặn 600 dòng cho tệp TypeScript nguồn (miễn tệp test)."""
    errors: list[str] = []
    warnings: list[str] = []
    for path in files:
        if path.suffix.lower() not in {".ts", ".tsx"}:
            continue
        rel = path.relative_to(root).as_posix()
        rel_parts = path.relative_to(root).parts
        if "tests" in rel_parts or path.name.endswith((".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")):
            continue
        line_count = len(path.read_text(encoding="utf-8-sig", errors="replace").splitlines())
        if line_count > max_lines:
            errors.append(f"{rel}: vượt giới hạn dòng ({line_count} > {max_lines})")
        elif max_lines > 400 and line_count > 400:
            warnings.append(f"{rel}: vượt ngưỡng khuyến nghị 400 dòng ({line_count}/{max_lines})")
    return errors, warnings


def check_submission_hygiene(files: list[Path], root: Path) -> tuple[list[str], list[str]]:
    """Phát hiện tệp vượt ngưỡng 100 MB của GitHub và ảnh lỗi tạm còn sót trong `docs/`."""
    errors: list[str] = []
    warnings: list[str] = []
    for path in files:
        rel = path.relative_to(root).as_posix()
        size_bytes = path.stat().st_size
        size_mb = size_bytes / (1024 * 1024)
        if size_bytes > GIT_HARD_LIMIT_BYTES:
            errors.append(f"{rel}: kích thước {size_mb:.1f} MB vượt giới hạn 100 MB của GitHub; hãy dùng Release Assets hoặc nén nhỏ")
        elif size_bytes > GIT_WARN_BYTES:
            warnings.append(f"{rel}: tệp lớn {size_mb:.1f} MB (trên 50 MB); cân nhắc đặt ở GitHub Release nếu không cần trong git")
        if rel.startswith("docs/") and STALE_PROOF_RE.search(path.name):
            warnings.append(f"{rel}: có dấu hiệu tệp lỗi/tạm sót lại trong docs/; nên dọn sạch trước khi nộp")
    return errors, warnings


def run_preflight(
    root: Path,
    max_lines: int = 600,
    require_types: bool = False,
    changed_only: bool = False,
    base_ref: str = "HEAD",
    files: list[Path] | None = None,
    max_func_lines: int = 60,
) -> dict[str, Any]:
    """Thực thi trọn bộ kiểm tra tiền bàn giao trên thư mục dự án hoặc danh sách tệp đang sửa."""
    resolved = root.resolve()
    target_files = files if files is not None else iter_project_files(resolved, changed_only=changed_only, base_ref=base_ref)
    target_files = [p for p in target_files if _safe_source(p, resolved)]
    py_errors, py_warnings = check_python_files(target_files, resolved, max_lines, require_types, max_func_lines=max_func_lines)
    ts_errors, ts_warnings = check_ts_line_limits(target_files, resolved, max_lines)
    sec_errors = check_secrets_and_env(target_files, resolved)
    hygiene_errors, hygiene_warnings = check_submission_hygiene(target_files, resolved)
    crlf_warnings = check_git_crlf_hash_drift(target_files, resolved)
    errors = [*py_errors, *ts_errors, *sec_errors, *hygiene_errors]
    warnings = [*py_warnings, *ts_warnings, *hygiene_warnings, *crlf_warnings]
    return {
        "ok": not errors, "root": str(resolved), "mode": "changed" if changed_only else "full",
        "scanned_files": len(target_files), "errors": errors, "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh cho công cụ kiểm tra tiền bàn giao."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc dự án cần kiểm tra")
    parser.add_argument("--changed", action="store_true", help="Chỉ kiểm tra các tệp mới/đang sửa theo Git")
    parser.add_argument("--base", default="HEAD", help="Mốc Git đối chiếu khi bật --changed")
    parser.add_argument("--max-lines", type=int, default=600, help="Số dòng tối đa cho mỗi tệp nguồn logic")
    parser.add_argument("--require-types", action="store_true", help="Coi thiếu return type hint là lỗi chặn")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    args = parser.parse_args(argv)

    report = run_preflight(
        args.root, max_lines=args.max_lines, require_types=args.require_types,
        changed_only=args.changed, base_ref=args.base,
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if report["ok"] else "CHƯA ĐẠT"
        print(f"Preflight ({report['mode']}) {status}: đã quét {report['scanned_files']} tệp tại {report['root']}")
        for err in report["errors"]:
            print(f"  [LỖI] {err}")
        for warn in report["warnings"]:
            print(f"  [CẢNH BÁO] {warn}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
