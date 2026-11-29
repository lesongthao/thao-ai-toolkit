"""Kiểm toán giao diện tự động (Accessibility, CSS Hygiene, Dấu hiệu AI Slop) và cài Preset thương mại.

Chạy độc lập Python 3.12 stdlib:
    python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py --root <duong_dan_du_an> [--json]
    python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py presets [--json]
    python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py install --preset linear-dark --dest <file_or_dir> [--apply]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

UI_EXTENSIONS = {".tsx", ".jsx", ".html", ".vue", ".svelte", ".css"}
MARKUP_EXTENSIONS = {".tsx", ".jsx", ".html", ".vue", ".svelte"}
SKIP_DIRS = {
    ".git", ".venv", "venv", "env", "node_modules", "dist", "build", "out", ".vite",
    ".next", ".nuxt", ".svelte-kit", ".turbo", ".parcel-cache", "coverage", "target",
    "release", "bin", "obj", ".pio", "__pycache__", ".pytest_cache", ".ruff_cache",
    ".runs", ".agent-runs", ".workspace-rollout", ".agents", ".audit",
    ".upgrade-backups", ".sync-backups", "vendor", "artifacts",
}
ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
PRESET_DESCRIPTIONS: dict[str, str] = {
    "linear-dark": "Than chì tối giản cho Desktop App / Công cụ vận hành tốc độ cao (Electron, Tauri).",
    "stripe-editorial": "Nền sáng sắc nét cho Web SaaS, Cổng tri thức và Học viện AI.",
    "industrial-ops": "Console trực ca ISA-101 trầm tĩnh cho hệ thống Camera AI, Telemetry và IoT.",
    "showcase-concierge": "Giao diện sáng có chiều sâu với Hero, Dock tham số và Timeline cho AI Concierge & Demo sản phẩm.",
}

LINE_RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    (
        "P0",
        "NON_SEMANTIC_CLICK",
        re.compile(r"<(?:div|span)\b[^>]*\bonClick\s*=", re.IGNORECASE),
        "Dùng <div>/<span> gắn onClick gây mất hỗ trợ bàn phím; hãy đổi sang <button type=\"button\"> hoặc <a>.",
    ),
    (
        "P0",
        "ZOOM_DISABLED",
        re.compile(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b", re.IGNORECASE),
        "Cấm khóa phóng đại màn hình (user-scalable=no / maximum-scale=1); vi phạm khả năng tiếp cận WCAG.",
    ),
    (
        "P1",
        "OUTLINE_NONE_NO_FOCUS",
        re.compile(r"\boutline-none\b|outline\s*:\s*none", re.IGNORECASE),
        "Xóa viền tiêu điểm (outline-none) mà thiếu focus-visible:ring-* làm người dùng bàn phím mất dấu vị trí.",
    ),
    (
        "P1",
        "IMG_MISSING_ALT",
        re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.IGNORECASE),
        "Thẻ <img> thiếu thuộc tính alt (dùng alt=\"\" nếu là ảnh trang trí thuần túy).",
    ),
    (
        "P2",
        "TRANSITION_ALL",
        re.compile(r"\btransition-all\b|transition\s*:\s*all\b", re.IGNORECASE),
        "Tránh 'transition-all' gây giật bố cục; chỉ định rõ transition-colors, transition-opacity hoặc transition-transform.",
    ),
    (
        "P2",
        "LOW_CONTRAST_TEXT",
        re.compile(r"\btext-(?:slate|gray|zinc)-300\b"),
        "Chữ xám nhạt (text-slate-300/gray-300) dễ mù chữ trên nền sáng; ưu tiên text-slate-600/700 trở lên.",
    ),
    (
        "P2",
        "AI_SLOP_NEON_GRADIENT",
        re.compile(r"from-(?:purple|fuchsia|violet)-\d+[^\"'\n]*to-(?:pink|purple|indigo)-\d+"),
        "Dải màu tím-hồng neon đặc trưng 'AI Slop'; ưu tiên bảng màu trung tính Slate kết hợp nhấn Tech Blue / Emerald.",
    ),
    (
        "P3",
        "PASTE_BLOCKED",
        re.compile(r"onPaste\s*=\s*\{[^}]*preventDefault", re.IGNORECASE),
        "Không chặn thao tác dán (onPaste preventDefault) trên ô nhập liệu của người dùng.",
    ),
)

MARKUP_RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    (
        "P2",
        "AI_EM_DASH_MICROCOPY",
        re.compile(r">[^<\n]*\u2014|(?:title|label|placeholder|alt)\s*=\s*[\"'][^\"'\n]*\u2014|>[^<\n]*\s\u2013\s|>\s*---\s*<|[\"']---[\"']"),
        "Dùng dấu gạch dài (—, –) hoặc chuỗi rỗng '---' mang mùi AI trong UI; hãy viết tách ý ngắn hoặc dùng 'Không có dữ liệu'.",
    ),
    (
        "P2",
        "AI_DOT_SEPARATOR_SOUP",
        re.compile(r"(?:\s[\u00b7\u2022]\s)[^\n]{1,90}(?:\s[\u00b7\u2022]\s)"),
        "Chuỗi nối nhiều dấu chấm (· / •) trên một dòng nhãn gây rối mắt; hãy tách cột hoặc giữ tối đa 1 nhãn phụ.",
    ),
    (
        "P2",
        "AI_UNICODE_PSEUDO_ICON",
        re.compile(r"[\u2600\u263e\u21bb\u25b6\u25a0\u26a1\u2728\U0001f680\U0001f525\U0001f48e\U0001f3af\U0001f3c6]\s*[A-Za-zÀ-ỹĐđ0-9]"),
        "Dùng ký tự Unicode/emoji giả làm icon trước chữ; hãy thay bằng biểu tượng vector mảnh đồng nhất (Lucide 16px).",
    ),
)

CSS_RULES: tuple[tuple[str, str, re.Pattern[str], str], ...] = (
    (
        "P2",
        "CSS_RAW_SYSTEM_FONT",
        re.compile(r"font-family\s*:\s*['\"]?(?:system-ui|Segoe UI|Arial|sans-serif)\b", re.IGNORECASE),
        "Chưa khai báo phông thương mại tiếng Việt ('Plus Jakarta Sans', 'Inter') đứng trước font mặc định hệ điều hành.",
    ),
    (
        "P2",
        "CSS_GLOW_GRADIENT_SOUP",
        re.compile(r"text-shadow\s*:[^;\n]*rgba?\(|radial-gradient\([^;\n]*rgba\([^)]+\)[^;\n]*rgba\(", re.IGNORECASE),
        "Hiệu ứng phát sáng neon (text-shadow rgba / radial-gradient đa lớp) tạo cảm giác đồ chơi thiếu tinh tế.",
    ),
)

FOCUS_REPLACEMENT_RE = re.compile(r"focus-visible:|focus:ring", re.IGNORECASE)
TAG_TEXT_RE = re.compile(r">([^<>{}\n]{10,80})<")
NESTED_BOX_RE = re.compile(r"""class(?:Name)?\s*=\s*["'{][^"'\n]*(?:-(?:card|pill|badge|bay|emblem|tile)\b|\b(?:card|pill|badge)\b|\bborder\b[^\n"']*\brounded-)""")


def configure_stdio() -> None:
    """Đảm bảo luồng xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _is_comment_line(stripped: str) -> bool:
    """Nhận diện nhanh dòng chú thích mã nguồn để tránh cảnh báo giả."""
    return stripped.startswith(("//", "/*", "*", "*/", "{/*", "<!--"))


def _has_screaming_caps(line: str) -> bool:
    """Phát hiện văn bản giao diện in hoa toàn bộ dài từ 2 từ trở lên."""
    for m in TAG_TEXT_RE.finditer(line):
        txt = m.group(1).strip()
        words = [w for w in txt.split() if any(ch.isalpha() for ch in w)]
        if len(txt) >= 10 and len(words) >= 2 and txt == txt.upper() and txt != txt.lower():
            return True
    return False


def _discover_ui_files(target: Path) -> list[Path]:
    """Liệt kê tệp UI tôn trọng `.gitignore` để bỏ qua thư mục build."""
    if (target / ".git").exists():
        try:
            proc = subprocess.run(
                ["git", "-C", str(target), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                capture_output=True, timeout=5, check=False,
            )
            if proc.returncode == 0:
                found: list[Path] = []
                for raw in proc.stdout.split(b"\x00"):
                    if not raw:
                        continue
                    parts = tuple(p for p in raw.decode("utf-8", errors="replace").replace("\\", "/").split("/") if p and p != ".")
                    if any(part in SKIP_DIRS for part in parts):
                        continue
                    fp = target / Path(*parts)
                    if fp.suffix.lower() in UI_EXTENSIONS and fp.is_file() and _safe_ui_path(fp, target):
                        found.append(fp)
                return sorted(found)
        except (OSError, subprocess.TimeoutExpired):
            pass

    files: list[Path] = []
    for dirpath, dirs, filenames in os.walk(target, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and _safe_ui_path(Path(dirpath, d), target))
        base = Path(dirpath)
        for fname in sorted(filenames):
            fp = base / fname
            if fp.suffix.lower() in UI_EXTENSIONS and fp.is_file() and _safe_ui_path(fp, target):
                files.append(fp)
    return files


def _safe_ui_path(path: Path, root: Path) -> bool:
    """Chặn liên kết và thư mục riêng tư trước khi đọc tệp giao diện."""
    if not path.is_relative_to(root):
        return False
    parts = path.relative_to(root).parts
    if ".." in parts or any(p.casefold().startswith(".env") or p.casefold() in {".ssh", ".aws", ".codex", ".gemini"} for p in parts):
        return False
    return not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents) if p != root and p.is_relative_to(root))


def _audit_line_rules(rel: str, ext: str, idx: int, line: str) -> list[dict[str, Any]]:
    """Áp dụng tập quy tắc theo dòng tùy vào loại tệp markup hoặc CSS."""
    hits: list[dict[str, Any]] = []
    stripped = line.strip()
    is_comment = _is_comment_line(stripped)
    rules = list(LINE_RULES)
    if not is_comment:
        if ext in MARKUP_EXTENSIONS:
            rules.extend(MARKUP_RULES)
        if ext == ".css":
            rules.extend(CSS_RULES)
    for severity, code, pattern, message in rules:
        if not pattern.search(line):
            continue
        if code == "OUTLINE_NONE_NO_FOCUS" and FOCUS_REPLACEMENT_RE.search(line):
            continue
        hits.append({"file": rel, "line": idx, "severity": severity, "rule": code, "message": message})
    if not is_comment and ext in MARKUP_EXTENSIONS and _has_screaming_caps(line):
        hits.append({
            "file": rel, "line": idx, "severity": "P3", "rule": "AI_ALL_CAPS_SCREAMING",
            "message": "Lạm dụng IN HOA nhiều từ liên tiếp tạo cảm giác thô cứng; hãy chuyển sang chữ thường đầu câu (Sentence case).",
        })
    return hits


def _audit_file_structure(rel: str, ext: str, lines: list[str]) -> list[dict[str, Any]]:
    """Kiểm tra mật độ lồng hộp/pill quá dày trên markup và lạm dụng `!important` trong CSS."""
    hits: list[dict[str, Any]] = []
    if ext == ".css":
        imp_lines = [
            i for i, ln in enumerate(lines, start=1)
            if not _is_comment_line(ln.strip())
            for _ in range(ln.count("!important"))
        ]
        if len(imp_lines) > 3:
            hits.append({
                "file": rel, "line": imp_lines[3], "severity": "P2", "rule": "CSS_IMPORTANT_OVERUSE",
                "message": f"Lạm dụng `!important` ({len(imp_lines)} lần); hãy gom biến màu về 1 tệp tokens gốc thay vì viết CSS vá chồng.",
            })
        return hits

    if ext in MARKUP_EXTENSIONS:
        window: list[int] = []
        cooldown_until = 0
        for idx, ln in enumerate(lines, start=1):
            if _is_comment_line(ln.strip()) or idx <= cooldown_until or not NESTED_BOX_RE.search(ln):
                continue
            window = [w for w in window if idx - w < 10] + [idx]
            if len(window) >= 4:
                hits.append({
                    "file": rel, "line": idx, "severity": "P2", "rule": "CARD_NESTING_SOUP",
                    "message": "Mật độ thẻ/viền/pill lồng nhau quá dày trong cụm 10 dòng; thay bằng 1 chỉ số thoáng + đường kẻ mảnh 1px.",
                })
                window, cooldown_until = [], idx + 8
    return hits


def audit_ui_file(path: Path, root: Path) -> list[dict[str, Any]]:
    """Quét một tệp giao diện để phát hiện lỗi Accessibility, CSS Hygiene và mùi AI Slop."""
    rel = path.relative_to(root).as_posix() if path != root else path.name
    ext = path.suffix.lower()
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    findings: list[dict[str, Any]] = []
    for idx, line in enumerate(lines, start=1):
        findings.extend(_audit_line_rules(rel, ext, idx, line))
    findings.extend(_audit_file_structure(rel, ext, lines))
    return findings


def scan_ui_tree(target: Path, files: list[Path] | None = None) -> dict[str, Any]:
    """Quét toàn bộ tệp giao diện trong thư mục mục tiêu hoặc danh sách tệp chỉ định."""
    _reject_links(target)
    target = target.expanduser().resolve()
    if not target.exists():
        raise FileNotFoundError(f"Đường dẫn UI không tồn tại: {target}")
    if target.is_file():
        ui_files, base = [target], target.parent
    else:
        base = target
        ui_files = [p for p in files if p.suffix.lower() in UI_EXTENSIONS] if files is not None else _discover_ui_files(target)

    ui_files = [f for f in ui_files if _safe_ui_path(f, base)]
    findings: list[dict[str, Any]] = []
    for f in ui_files:
        findings.extend(audit_ui_file(f, base))
    blocking = sum(1 for item in findings if item["severity"] in {"P0", "P1"})
    return {"ok": len(findings) == 0, "blocking_count": blocking, "scanned_files": len(ui_files), "findings": findings}


def list_presets() -> dict[str, Any]:
    """Liệt kê danh sách các bộ CSS thương mại dựng sẵn trong `super-frontend-ui/assets`."""
    items = []
    for name, desc in PRESET_DESCRIPTIONS.items():
        fp = ASSETS_DIR / f"{name}.css"
        items.append({"name": name, "exists": fp.is_file(), "path": str(fp), "description": desc})
    return {"ok": all(i["exists"] for i in items), "presets": items}


def install_preset(preset: str, dest: Path, apply: bool = False) -> dict[str, Any]:
    """Cài tệp CSS preset thương mại vào dự án đích (mặc định dry-run khi `apply=False`)."""
    clean = preset.strip().lower()
    src = ASSETS_DIR / f"{clean}.css"
    if clean not in PRESET_DESCRIPTIONS or not src.is_file():
        raise ValueError(f"Không tìm thấy preset `{preset}`. Chọn một trong: {', '.join(PRESET_DESCRIPTIONS)}.")
    _reject_links(dest)
    resolved_dest = dest.expanduser().resolve()
    target_file = (resolved_dest / f"{clean}.css") if (resolved_dest.is_dir() or resolved_dest.suffix.lower() != ".css") else resolved_dest
    if target_file.is_symlink() or resolved_dest.is_symlink():
        raise ValueError(f"Từ chối ghi đè symlink không an toàn: {target_file}")
    if apply:
        target_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target_file)
    return {"ok": True, "mode": "apply" if apply else "dry-run", "preset": clean, "source": str(src), "dest": str(target_file)}


def _reject_links(path: Path) -> None:
    """Từ chối symlink/junction trước resolve khi quét hoặc ghi preset."""
    expanded = path.expanduser().absolute()
    for item in (expanded, *expanded.parents):
        if item.is_symlink() or item.is_junction():
            raise ValueError(f"Từ chối symlink/junction: {item}")


def _build_parser() -> argparse.ArgumentParser:
    """Xây dựng bộ phân tích tham số dòng lệnh cho kiểm toán UI và quản lý Preset."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("audit", help="Kiểm toán Accessibility, CSS Hygiene và AI Slop")
    pa.add_argument("--root", type=Path, default=Path("."))
    pa.add_argument("--json", action="store_true")

    pp = sub.add_parser("presets", help="Liệt kê 3 bộ CSS thương mại dựng sẵn")
    pp.add_argument("--json", action="store_true")

    pi = sub.add_parser("install", help="Sao chép CSS preset vào dự án đích (mặc định xem trước)")
    pi.add_argument("--preset", required=True, choices=tuple(PRESET_DESCRIPTIONS))
    pi.add_argument("--dest", type=Path, required=True)
    pi.add_argument("--apply", action="store_true")
    pi.add_argument("--json", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh hỗ trợ cả cờ `--root` truyền thống lẫn subcommand `audit`/`presets`/`install`."""
    configure_stdio()
    raw = list(sys.argv[1:] if argv is None else argv)
    if not raw or raw[0] not in {"audit", "presets", "install", "-h", "--help"}:
        raw = ["audit", *raw]
    args = _build_parser().parse_args(raw)

    if args.cmd == "presets":
        res = list_presets()
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else "\n".join(f"- {p['name']}: {p['description']}" for p in res["presets"]))
        return 0 if res["ok"] else 1
    if args.cmd == "install":
        res = install_preset(args.preset, args.dest, apply=args.apply)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else f"{res['mode']}: {res['preset']} -> {res['dest']}")
        return 0

    report = scan_ui_tree(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif report["ok"]:
        print(f"UI Audit ĐẠT: đã quét {report['scanned_files']} tệp giao diện tại {args.root.resolve()}")
    else:
        print(f"UI Audit PHÁT HIỆN {len(report['findings'])} VẤN ĐỀ (P0/P1 nghiêm trọng: {report['blocking_count']}):")
        for item in report["findings"]:
            print(f"  {item['file']}:{item['line']} - [{item['severity']}/{item['rule']}] {item['message']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
