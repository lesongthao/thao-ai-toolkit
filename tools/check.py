"""Cổng kiểm tra tổng hợp 1 lệnh (chuẩn 400/600, hàm <=60L, `--changed` và tự nhận diện không gian mẹ)."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
from types import ModuleType
from typing import Any

try:
    from .common import configure_output
    from .git_files import discover_subrepos, git_head_summary, list_project_files
except ImportError:
    from common import configure_output
    from git_files import discover_subrepos, git_head_summary, list_project_files

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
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


def _detect_domains(files: list[Path]) -> tuple[bool, bool, bool]:
    """Phát hiện trên chính danh sách tệp mục tiêu có giao diện Web, Markdown hay Game Three.js/WebGL."""
    has_ui, has_md, has_game = False, False, False
    for p in files:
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


def _collect_domain_sections(
    root: Path, files: list[Path], sections: dict[str, Any], errors: list[str], warnings: list[str]
) -> None:
    """Chạy lần lượt các cổng kiểm toán UI, Markdown/Mermaid và Game 3D theo loại tệp phát hiện."""
    has_ui, has_md, has_game = _detect_domains(files)
    if has_ui:
        ui_rep = _load_script("skills/super-frontend-ui/scripts/ui_slop_audit.py", "toolkit_ui_audit").scan_ui_tree(root, files=files)
        ui_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in ui_rep["findings"] if i["severity"] in {"P0", "P1"}]
        ui_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in ui_rep["findings"] if i["severity"] not in {"P0", "P1"}]
        sections["ui"] = {"ok": len(ui_block) == 0, "scanned_files": ui_rep["scanned_files"], "findings": [*ui_block, *ui_warn]}
        errors.extend(ui_block)
        warnings.extend(ui_warn)
    if has_md:
        md_rep = _load_script("skills/super-markdown-docs/scripts/md_quality_check.py", "toolkit_md_audit").scan_markdown_tree(root, files=files)
        md_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in md_rep["findings"] if i["severity"] == "P0"]
        md_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in md_rep["findings"] if i["severity"] != "P0"]
        sections["markdown"] = {"ok": len(md_block) == 0, "scanned_files": md_rep["scanned_files"], "findings": [*md_block, *md_warn]}
        errors.extend(md_block)
        warnings.extend(md_warn)
    if has_game:
        g_rep = _load_script("skills/super-creative-3d-game/scripts/game_craft_audit.py", "toolkit_game_audit").audit_game_project(root, files=files)
        g_block = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in g_rep["findings"] if i["severity"] in {"P0", "P1"}]
        g_warn = [f"{i['file']}:{i['line']} [{i['severity']}/{i['rule']}] {i['message']}" for i in g_rep["findings"] if i["severity"] not in {"P0", "P1"}]
        sections["game_3d"] = {"ok": g_rep["ok"], "scanned_files": g_rep["scanned_files"], "findings": [*g_block, *g_warn]}
        errors.extend(g_block)
        warnings.extend(g_warn)


def _check_umbrella_workspace(
    root: Path, subrepos: list[Path], max_lines: int, strict: bool, changed_only: bool, base_ref: str
) -> dict[str, Any]:
    """Xử lý kiểm tra khi đứng ở thư mục mẹ đa dự án (`AI_Workspace`): gom theo kho con đang `dirty`."""
    dirty_repos = [r for r in subrepos if int(git_head_summary(r)["dirty_count"]) > 0]
    if not changed_only:
        dirty_names = [r.relative_to(root).as_posix() for r in dirty_repos]
        note = (
            f"Thư mục mẹ chứa {len(subrepos)} kho Git con ({len(dirty_names)} kho đang sửa: "
            f"{', '.join(dirty_names[:5])}). Hãy chạy `tk.py check --root <du_an_con>` hoặc bật `--changed`."
        )
        return {
            "ok": True, "root": str(root), "mode": "umbrella", "scanned_files": len(subrepos),
            "error_count": 0, "warning_count": 0, "errors": [], "warnings": [],
            "note": note, "sections": {"umbrella": {"subrepo_count": len(subrepos), "dirty_repos": dirty_names}},
        }

    errors: list[str] = []
    warnings: list[str] = []
    scanned = 0
    per_repo: dict[str, Any] = {}
    for sub in dirty_repos:
        rel = sub.relative_to(root).as_posix()
        rep = run_unified_check(sub, max_lines=max_lines, strict=strict, changed_only=True, base_ref=base_ref)
        scanned += int(rep["scanned_files"])
        per_repo[rel] = {"ok": rep["ok"], "scanned_files": rep["scanned_files"], "errors": rep["errors"], "warnings": rep["warnings"]}
        errors.extend(f"[{rel}] {e}" for e in rep["errors"])
        warnings.extend(f"[{rel}] {w}" for w in rep["warnings"])
    return {
        "ok": len(errors) == 0, "root": str(root), "mode": "umbrella-changed", "scanned_files": scanned,
        "error_count": len(errors), "warning_count": len(warnings), "errors": errors, "warnings": warnings,
        "sections": {"umbrella": per_repo},
    }


def run_unified_check(
    root_dir: str | Path,
    max_lines: int = 600,
    strict: bool = False,
    changed_only: bool = False,
    base_ref: str = "HEAD",
) -> dict[str, Any]:
    """Chạy toàn bộ cổng kiểm tra trên dự án đơn lẻ hoặc phạm vi đang sửa của không gian mẹ."""
    root = Path(root_dir).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Thư mục dự án không tồn tại: {root}")
    subrepos = discover_subrepos(root)
    if len(subrepos) >= 2:
        return _check_umbrella_workspace(root, subrepos, max_lines, strict, changed_only, base_ref)

    files = list_project_files(root, changed_only=changed_only, base_ref=base_ref)
    preflight_mod = _load_script("skills/thao-qa/scripts/preflight_check.py", "toolkit_preflight")
    pre = preflight_mod.run_preflight(
        root, max_lines=max_lines, require_types=strict, changed_only=changed_only, base_ref=base_ref, files=files,
    )
    sections: dict[str, Any] = {"preflight": {"ok": pre["ok"], "errors": pre["errors"], "warnings": pre["warnings"]}}
    errors, warnings = list(pre["errors"]), list(pre["warnings"])
    _collect_domain_sections(root, files, sections, errors, warnings)
    if strict and warnings:
        errors.extend(f"[STRICT] {w}" for w in warnings)
    return {
        "ok": len(errors) == 0, "root": str(root), "mode": "changed" if changed_only else "full",
        "scanned_files": len(files), "error_count": len(errors), "warning_count": len(warnings),
        "errors": errors, "warnings": warnings, "sections": sections,
    }


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh kiểm tra tổng hợp dự án."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục gốc dự án cần kiểm tra")
    parser.add_argument("--changed", action="store_true", help="Chỉ kiểm tra các tệp mới hoặc đang sửa trong Git")
    parser.add_argument("--base", default="HEAD", help="Mốc Git đối chiếu khi bật --changed")
    parser.add_argument("--max-lines", type=int, default=600, help="Ngưỡng chặn cứng cho tệp logic")
    parser.add_argument("--strict", action="store_true", help="Nâng toàn bộ cảnh báo thành lỗi chặn")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    args = parser.parse_args(argv)

    rep = run_unified_check(args.root, max_lines=args.max_lines, strict=args.strict, changed_only=args.changed, base_ref=args.base)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if rep["ok"] else "CHƯA ĐẠT"
        print(
            f"Kiểm tra tổng hợp ({rep['mode']}) {status}: {rep['scanned_files']} tệp tại {rep['root']} "
            f"| Lỗi: {rep['error_count']} | Cảnh báo: {rep['warning_count']}"
        )
        if rep.get("note"):
            print(f"  [GỢI Ý] {rep['note']}")
        for e in rep["errors"]:
            print(f"  [LỖI] {e}")
        for w in rep["warnings"][:15]:
            print(f"  [CẢNH BÁO] {w}")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
