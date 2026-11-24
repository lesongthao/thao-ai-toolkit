"""Cổng kiểm tra tổng hợp 1 lệnh: Code/Secrets, UI Slop/A11y, Markdown/Mermaid và Game 3D."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
from types import ModuleType
from typing import Any

try:
    from .common import configure_output
except ImportError:
    from common import configure_output

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__",
    ".pytest_cache", ".ruff_cache", ".runs", ".agents", ".audit", ".upgrade-backups",
}
UI_EXTS = {".html", ".tsx", ".jsx", ".css", ".vue", ".svelte"}
GAME_EXTS = {".ts", ".tsx", ".js"}


def _load_script(rel_path: str, mod_name: str) -> ModuleType:
    """Nạp động các script kiểm toán hiện có trong kho mà không nhân bản logic."""
    path = TOOLKIT_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(mod_name, path)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Không tìm thấy script kiểm toán: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _scan_presence(root: Path) -> tuple[bool, bool, bool]:
    """Phát hiện dự án có tệp UI, Markdown hay dự án Game Three.js/WebGL."""
    has_ui = False
    has_md = False
    has_game = False
    for p in root.rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        ext = p.suffix.lower()
        if ext in UI_EXTS:
            has_ui = True
        elif ext == ".md":
            has_md = True
        if not has_game and ext in GAME_EXTS:
            try:
                head = p.read_text(encoding="utf-8", errors="ignore")[:4000]
                if "three" in head.lower() or "WebGL2RenderingContext" in head:
                    has_game = True
            except OSError:
                pass
        if has_ui and has_md and has_game:
            break
    return has_ui, has_md, has_game


def run_unified_check(root_dir: str | Path, max_lines: int = 500, strict: bool = False) -> dict[str, Any]:
    """Chạy toàn bộ cổng kiểm tra phù hợp với loại tệp hiện có trong dự án."""
    root = Path(root_dir).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Thư mục dự án không tồn tại: {root}")

    has_ui, has_md, has_game = _scan_presence(root)
    preflight_mod = _load_script("skills/thao-qa/scripts/preflight_check.py", "toolkit_preflight")
    pre = preflight_mod.run_preflight(root, max_lines=max_lines, require_types=strict)

    sections: dict[str, Any] = {
        "preflight": {
            "ok": pre["ok"],
            "errors": pre["errors"],
            "warnings": pre["warnings"],
        }
    }
    errors: list[str] = list(pre["errors"])
    warnings: list[str] = list(pre["warnings"])

    if has_ui:
        ui_mod = _load_script("skills/super-frontend-ui/scripts/ui_slop_audit.py", "toolkit_ui_audit")
        ui_rep = ui_mod.scan_ui_tree(root)
        ui_msgs = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in ui_rep["findings"]]
        ui_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in ui_rep["findings"] if i["severity"] in {"P0", "P1"}]
        ui_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in ui_rep["findings"] if i["severity"] not in {"P0", "P1"}]
        sections["ui"] = {"ok": len(ui_block) == 0, "scanned_files": ui_rep["scanned_files"], "findings": ui_msgs}
        errors.extend(ui_block)
        warnings.extend(ui_warn)

    if has_md:
        md_mod = _load_script("skills/super-markdown-docs/scripts/md_quality_check.py", "toolkit_md_audit")
        md_rep = md_mod.scan_markdown_tree(root)
        md_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in md_rep["findings"] if i["severity"] == "P0"]
        md_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in md_rep["findings"] if i["severity"] != "P0"]
        sections["markdown"] = {"ok": len(md_block) == 0, "scanned_files": md_rep["scanned_files"], "findings": [*md_block, *md_warn]}
        errors.extend(md_block)
        warnings.extend(md_warn)

    if has_game:
        game_mod = _load_script("skills/super-creative-3d-game/scripts/game_craft_audit.py", "toolkit_game_audit")
        g_rep = game_mod.audit_game_project(root)
        g_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in g_rep["findings"] if i["severity"] in {"P0", "P1"}]
        g_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in g_rep["findings"] if i["severity"] not in {"P0", "P1"}]
        sections["game_3d"] = {"ok": g_rep["ok"], "scanned_files": g_rep["scanned_files"], "findings": [*g_block, *g_warn]}
        errors.extend(g_block)
        warnings.extend(g_warn)

    if strict and warnings:
        errors.extend(f"[STRICT] {w}" for w in warnings)

    return {
        "ok": len(errors) == 0,
        "root": str(root),
        "scanned_files": pre["scanned_files"],
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "sections": sections,
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh kiểm tra tổng hợp dự án."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc dự án cần kiểm tra")
    parser.add_argument("--max-lines", type=int, default=500, help="Ngưỡng chặn cứng cho tệp logic")
    parser.add_argument("--strict", action="store_true", help="Nâng toàn bộ cảnh báo thành lỗi chặn")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    args = parser.parse_args(argv)

    rep = run_unified_check(args.root, max_lines=args.max_lines, strict=args.strict)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if rep["ok"] else "CHƯA ĐẠT"
        print(f"Kiểm tra tổng hợp {status}: {rep['scanned_files']} tệp tại {rep['root']} | Lỗi: {rep['error_count']} | Cảnh báo: {rep['warning_count']}")
        for e in rep["errors"]:
            print(f"  [LỖI] {e}")
        for w in rep["warnings"][:15]:
            print(f"  [CẢNH BÁO] {w}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
