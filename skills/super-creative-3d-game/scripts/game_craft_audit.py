"""Kiểm toán mã nguồn Game 3D & WebGL2: cô lập lõi, Focus Trap, God Mode, CSS và vệ sinh phát hành.

Chạy độc lập bằng thư viện chuẩn Python 3.12+:
    python -X utf8 -B skills/super-creative-3d-game/scripts/game_craft_audit.py --root <duong_dan_du_an> [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "__pycache__", "node_modules",
    "dist", "build", "out", ".vite", ".next", ".nuxt", ".turbo", ".parcel-cache",
    "coverage", "target", "release", "bin", "obj", ".pio", ".runs", ".agent-runs",
    ".workspace-rollout", ".agents", ".audit", ".upgrade-backups", ".sync-backups",
    "vendor", "artifacts",
}

CORE_FORBIDDEN_RE = re.compile(r"\b(?:three|node:fs|document|window|Math\.random|Date\.now)\b")
INPUT_SWALLOW_RE = re.compile(r"instanceof\s+HTMLInputElement\s*\)\s*return\b")
GODMODE_INVULN_RE = re.compile(r"\.invuln\s*=\s*Math\.max\(")
CSS_TRANSITION_ALL_RE = re.compile(r"\btransition\s*:\s*all\b", re.IGNORECASE)
FAILURE_SCREENSHOT_RE = re.compile(r"(?:failure|failed|error).*\.(?:png|jpg|jpeg)$", re.IGNORECASE)
GIT_LIMIT_MB = 95.0


def configure_stdio() -> None:
    """Đảm bảo luồng xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def iter_project_files(root: Path) -> list[Path]:
    """Liệt kê toàn bộ tệp nguồn và bằng chứng tôn trọng `.gitignore`, bỏ qua `out/` và `.vite/`."""
    if (root / ".git").exists():
        try:
            proc = subprocess.run(
                ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                capture_output=True, timeout=5, check=False,
            )
            if proc.returncode == 0:
                found: list[Path] = []
                for raw in proc.stdout.split(b"\x00"):
                    if not raw:
                        continue
                    rel = raw.decode("utf-8", errors="replace").replace("\\", "/")
                    parts = tuple(p for p in rel.split("/") if p and p != ".")
                    if any(part in SKIP_DIRS for part in parts):
                        continue
                    fp = root / Path(*parts)
                    if fp.is_file() and not fp.is_symlink():
                        found.append(fp)
                return sorted(found)
        except (OSError, subprocess.TimeoutExpired):
            pass

    items: list[Path] = []
    for dirpath, dirs, filenames in os.walk(root, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not Path(dirpath, d).is_symlink())
        base = Path(dirpath)
        for fname in sorted(filenames):
            fp = base / fname
            if fp.is_file() and not fp.is_symlink():
                items.append(fp)
    return items


def check_source_file(path: Path, root: Path) -> list[dict[str, Any]]:
    """Quét một tệp mã nguồn để phát hiện lỗi cô lập lõi, focus trap, cheat flicker hoặc CSS transition."""
    rel = path.relative_to(root).as_posix()
    suffix = path.suffix.lower()
    findings: list[dict[str, Any]] = []
    if suffix not in {".ts", ".tsx", ".js", ".jsx", ".css"}:
        return findings

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for lineno, line in enumerate(lines, start=1):
        if rel.startswith("src/core/") and suffix in {".ts", ".tsx", ".js", ".jsx"}:
            match = CORE_FORBIDDEN_RE.search(line)
            if match:
                findings.append({
                    "severity": "P0", "rule": "CORE_IMPORTS_BROWSER", "file": rel, "line": lineno,
                    "message": f"Lõi src/core không được phụ thuộc '{match.group(0)}' để giữ nguyên Test Contract tất định.",
                })
        if suffix in {".ts", ".tsx", ".js", ".jsx"} and INPUT_SWALLOW_RE.search(line):
            findings.append({
                "severity": "P2", "rule": "INPUT_FOCUS_SWALLOW", "file": rel, "line": lineno,
                "message": "Chặn phím trên mọi HTMLInputElement sẽ kẹt điều khiển sau khi tích checkbox/range; hãy loại trừ checkbox và range.",
            })
        if "cheat" in path.name.lower() and GODMODE_INVULN_RE.search(line):
            findings.append({
                "severity": "P2", "rule": "GODMODE_INVULN_BLINK", "file": rel, "line": lineno,
                "message": "Ép invuln liên tục dễ làm nhân vật nhấp nháy tàng hình; hãy dùng vòng hào quang god-aura và hoàn máu sau step.",
            })
        if suffix == ".css" and CSS_TRANSITION_ALL_RE.search(line):
            findings.append({
                "severity": "P2", "rule": "TRANSITION_ALL_CSS", "file": rel, "line": lineno,
                "message": "Hạn chế 'transition: all' trên button/tab gây lem màu khi chuyển trạng thái nhanh.",
            })
    return findings


def check_media_and_proof_hygiene(path: Path, root: Path) -> list[dict[str, Any]]:
    """Kiểm tra kích thước media sắp đưa lên Git và phát hiện ảnh lỗi tạm sót lại."""
    rel = path.relative_to(root).as_posix()
    findings: list[dict[str, Any]] = []
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > GIT_LIMIT_MB:
        findings.append({
            "severity": "P1", "rule": "LARGE_GIT_MEDIA", "file": rel, "line": 1,
            "message": f"Tệp nặng {size_mb:.1f} MB gần/vượt giới hạn 100 MB của GitHub; hãy nén nhỏ hơn hoặc tải thẳng lên Release Assets.",
        })
    if rel.startswith("docs/proof/") and FAILURE_SCREENSHOT_RE.search(path.name):
        findings.append({
            "severity": "P1", "rule": "STALE_FAILURE_ARTIFACT", "file": rel, "line": 1,
            "message": "Còn sót ảnh chụp lỗi tạm trong thư mục bằng chứng docs/proof; cần xóa sạch trước khi nộp.",
        })
    return findings


def audit_game_project(root: Path, files: list[Path] | None = None) -> dict[str, Any]:
    """Chạy toàn bộ bộ kiểm toán Game 3D và trả về báo cáo phân mức P0–P2."""
    resolved = root.resolve()
    target_files = files if files is not None else iter_project_files(resolved)
    findings: list[dict[str, Any]] = []
    for path in target_files:
        findings.extend(check_source_file(path, resolved))
        findings.extend(check_media_and_proof_hygiene(path, resolved))

    blocking = [item for item in findings if item["severity"] in {"P0", "P1"}]
    return {
        "ok": not blocking,
        "root": str(resolved),
        "scanned_files": len(target_files),
        "blocking_count": len(blocking),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh cho công cụ kiểm toán đồ họa & vệ sinh game 3D."""
    configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc dự án game cần kiểm tra")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả dưới dạng JSON")
    args = parser.parse_args(argv)

    report = audit_game_project(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if report["ok"] else "CHƯA ĐẠT"
        print(f"Game Craft Audit {status}: đã quét {report['scanned_files']} tệp tại {report['root']}")
        for item in report["findings"]:
            print(f"  [{item['severity']}][{item['rule']}] {item['file']}:{item['line']} -> {item['message']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
