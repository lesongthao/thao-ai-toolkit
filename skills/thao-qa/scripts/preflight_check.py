"""Kiểm tra tiền bàn giao (Preflight Check) cho dự án Python/AI đa nền tảng Windows–Linux.

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python scripts/preflight_check.py --root <duong_dan_du_an> [--max-lines 500] [--require-types] [--json]
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".runs",
    ".agents",
    ".audit",
    ".upgrade-backups",
    "vendor",
    "dist",
    "build",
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


def iter_project_files(root: Path) -> list[Path]:
    """Duyệt danh sách tệp trong dự án, bỏ qua các thư mục môi trường ảo và bộ đệm."""
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.is_file() and not path.is_symlink():
            found.append(path)
    return found


def check_python_files(files: list[Path], root: Path, max_lines: int, require_types: bool) -> tuple[list[str], list[str]]:
    """Kiểm tra giới hạn số dòng, cú pháp AST và chú thích kiểu trả về của các tệp Python."""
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
            elif max_lines > 300 and line_count > 300:
                warnings.append(f"{rel}: vượt ngưỡng khuyến nghị 300 dòng ({line_count}/{max_lines})")
        try:
            tree = ast.parse(text, filename=rel)
        except SyntaxError as exc:
            errors.append(f"{rel}:{exc.lineno}: lỗi cú pháp Python ({exc.msg})")
            continue

        missing_ret: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("__") and node.name.endswith("__"):
                    continue
                if node.returns is None:
                    missing_ret.append(f"{node.name}@L{node.lineno}")
        if missing_ret:
            msg = f"{rel}: hàm thiếu chú thích kiểu trả về ({', '.join(missing_ret[:5])})"
            if require_types:
                errors.append(msg)
            else:
                warnings.append(msg)
    return errors, warnings


def check_secrets_and_env(files: list[Path], root: Path) -> list[str]:
    """Phát hiện tệp .env lộ ra Git hoặc chuỗi khóa API nhạy cảm nằm trực tiếp trong mã nguồn."""
    errors: list[str] = []
    env_file = root / ".env"
    if env_file.is_file() and (root / ".git").exists():
        proc = subprocess.run(
            ["git", "-C", str(root), "check-ignore", "-q", ".env"],
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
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
    head_check = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
        capture_output=True,
        check=False,
    )
    if head_check.returncode != 0:
        return []

    warnings: list[str] = []
    data_exts = {".jsonl", ".csv", ".tsv", ".yaml", ".yml"}
    for path in files:
        if path.suffix.lower() not in data_exts:
            continue
        rel = path.relative_to(root).as_posix()
        show = subprocess.run(
            ["git", "-C", str(root), "show", f"HEAD:{rel}"],
            capture_output=True,
            check=False,
        )
        if show.returncode != 0:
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


def check_ts_line_limits(files: list[Path], root: Path, max_lines: int) -> list[str]:
    """Kiểm tra giới hạn số dòng tối đa cho các tệp TypeScript nguồn (miễn tệp test)."""
    errors: list[str] = []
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
    return errors


def check_submission_hygiene(files: list[Path], root: Path) -> tuple[list[str], list[str]]:
    """Phát hiện tệp vượt ngưỡng 100 MB của GitHub và ảnh lỗi tạm còn sót trong docs/."""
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


def run_preflight(root: Path, max_lines: int = 500, require_types: bool = False) -> dict[str, Any]:
    """Thực thi trọn bộ kiểm tra tiền bàn giao trên thư mục dự án."""
    resolved = root.resolve()
    files = iter_project_files(resolved)
    py_errors, py_warnings = check_python_files(files, resolved, max_lines, require_types)
    ts_errors = check_ts_line_limits(files, resolved, max_lines)
    sec_errors = check_secrets_and_env(files, resolved)
    hygiene_errors, hygiene_warnings = check_submission_hygiene(files, resolved)
    crlf_warnings = check_git_crlf_hash_drift(files, resolved)
    errors = [*py_errors, *ts_errors, *sec_errors, *hygiene_errors]
    warnings = [*py_warnings, *hygiene_warnings, *crlf_warnings]
    return {
        "ok": not errors,
        "root": str(resolved),
        "scanned_files": len(files),
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh cho công cụ kiểm tra tiền bàn giao."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc dự án cần kiểm tra")
    parser.add_argument("--max-lines", type=int, default=500, help="Số dòng tối đa cho mỗi tệp nguồn logic")
    parser.add_argument("--require-types", action="store_true", help="Coi thiếu return type hint là lỗi chặn")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dạng JSON")
    args = parser.parse_args(argv)

    report = run_preflight(args.root, max_lines=args.max_lines, require_types=args.require_types)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if report["ok"] else "CHƯA ĐẠT"
        print(f"Preflight {status}: đã quét {report['scanned_files']} tệp tại {report['root']}")
        for err in report["errors"]:
            print(f"  [LỖI] {err}")
        for warn in report["warnings"]:
            print(f"  [CẢNH BÁO] {warn}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
