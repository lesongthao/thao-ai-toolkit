"""CLI hợp nhất 1 cửa (`tk.py`) cho Thao AI Toolkit 2.4: `ws`, `map`, `outline`, `sym`, `diff`, `search`, `ui`, `clean`, `bundle`, `check`, `doctor`."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

try:
    from .check import main as check_main
    from .common import configure_output
    from .diff_impact import analyze_diff_impact, compact_code_search
    from .doctor import main as doctor_main
    from .init_project import TEMPLATES, init_project
    from .janitor import VALID_TIERS, run_janitor
    from .memory_store import format_session_brief, main as mem_main, save_handoff
    from .repo_map import build_repo_map, extract_symbol, outline_file
    from .workspace_hub import build_workspace_radar
except ImportError:
    from check import main as check_main
    from common import configure_output
    from diff_impact import analyze_diff_impact, compact_code_search
    from doctor import main as doctor_main
    from init_project import TEMPLATES, init_project
    from janitor import VALID_TIERS, run_janitor
    from memory_store import format_session_brief, main as mem_main, save_handoff
    from repo_map import build_repo_map, extract_symbol, outline_file
    from workspace_hub import build_workspace_radar


def _add_code_subparsers(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Đăng ký nhóm lệnh định vị mã nguồn và phân tích diff ACI."""
    pm = sub.add_parser("map", help="Sinh bản đồ AST xếp hạng PageRank (hoặc Radar nếu đứng ở không gian mẹ)")
    pm.add_argument("--root", default=".")
    pm.add_argument("--focus", default="")
    pm.add_argument("--max-chars", type=int, default=10000)
    pm.add_argument("--json", action="store_true")

    pw = sub.add_parser("ws", help="Quét Radar toàn bộ dự án con trong thư mục mẹ AI_Workspace")
    pw.add_argument("--root", default=".")
    pw.add_argument("--json", action="store_true")

    po = sub.add_parser("outline", help="Xem mục lục class/hàm kèm docstring của 1 tệp lớn")
    po.add_argument("--root", default=".")
    po.add_argument("--file", required=True)
    po.add_argument("--json", action="store_true")

    ps = sub.add_parser("sym", help="Đọc đúng 1 class/hàm cụ thể")
    ps.add_argument("--root", default=".")
    ps.add_argument("--file", required=True)
    ps.add_argument("--name", required=True)
    ps.add_argument("--json", action="store_true")

    pd_diff = sub.add_parser("diff", help="Phân tích tác động `git diff` theo ký hiệu AST & Blast Radius")
    pd_diff.add_argument("--root", default=".")
    pd_diff.add_argument("--base", default="HEAD")
    pd_diff.add_argument("--max-chars", type=int, default=8000)
    pd_diff.add_argument("--json", action="store_true")

    p_srch = sub.add_parser("search", help="Tìm kiếm chuỗi cô đọng kèm tên class/hàm bao quanh")
    p_srch.add_argument("--query", required=True)
    p_srch.add_argument("--root", default=".")
    p_srch.add_argument("--limit", type=int, default=30)
    p_srch.add_argument("--json", action="store_true")


def _build_parser() -> argparse.ArgumentParser:
    """Xây dựng bộ phân tích lệnh hợp nhất cho toàn bộ đồ nghề trong `2_Toolkit`."""
    parser = argparse.ArgumentParser(prog="tk", description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    _add_code_subparsers(sub)

    ph = sub.add_parser("handoff", help="Lưu bàn giao phiên kèm nhánh/commit Git tự động")
    ph.add_argument("--project", default=".")
    ph.add_argument("--summary", required=True)
    ph.add_argument("--next", default="")
    ph.add_argument("--verify", default="")

    sub.add_parser("brief", help="Xem tóm tắt ký ức phân tầng của dự án").add_argument("--project", default=".")
    sub.add_parser("mem", help="Chuyển tiếp lệnh bộ nhớ chi tiết (save/search/curate/pin/...)").add_argument("mem_args", nargs=argparse.REMAINDER)
    sub.add_parser("bundle", help="Kiểm toán split ML và gói Colab ZIP/SHA-256").add_argument("bundle_args", nargs=argparse.REMAINDER)
    sub.add_parser("ui", help="Kiểm toán AI Slop UI hoặc cài bộ CSS Preset thương mại").add_argument("ui_args", nargs=argparse.REMAINDER)

    p_cln = sub.add_parser("clean", help="Quét và dọn rác 3 tầng (cache, build out/dist, dormant .venv, deadcode)")
    p_cln.add_argument("--root", default=".")
    p_cln.add_argument("--tier", choices=VALID_TIERS, default="all")
    p_cln.add_argument("--days", type=int, default=14)
    p_cln.add_argument("--include-env", action="store_true")
    p_cln.add_argument("--apply", action="store_true")
    p_cln.add_argument("--json", action="store_true")

    pc = sub.add_parser("check", help="Chạy cổng kiểm tra tổng hợp (400/600 dòng, hàm <=60L, --changed)")
    pc.add_argument("--root", default=".")
    pc.add_argument("--changed", action="store_true")
    pc.add_argument("--base", default="HEAD")
    pc.add_argument("--max-lines", type=int, default=600)
    pc.add_argument("--strict", action="store_true")
    pc.add_argument("--json", action="store_true")

    pi = sub.add_parser("init", help="Khởi tạo khung dự án chuẩn")
    pi.add_argument("--template", choices=TEMPLATES, required=True)
    pi.add_argument("--target", required=True)
    pi.add_argument("--name", default="")
    pi.add_argument("--apply", action="store_true")

    pd = sub.add_parser("doctor", help="Chẩn đoán CLI, SQLite FTS5, plugin và hooks.json")
    pd.add_argument("--workspace", default="")
    pd.add_argument("--json", action="store_true")
    return parser


def _run_skill_script(rel_parts: tuple[str, ...], mod_name: str, extra_args: list[str]) -> int:
    """Nạp động script kiểm toán nội bộ trong `skills/` mà không nhân bản mã nguồn."""
    script = Path(__file__).resolve().parents[1].joinpath(*rel_parts)
    spec = importlib.util.spec_from_file_location(mod_name, script)
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Không tìm thấy script kỹ năng: {script}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return int(mod.main([a for a in extra_args if a != "--"]))


def _dispatch_code_cmd(args: argparse.Namespace) -> int:
    """Thực thi nhóm lệnh định vị mã nguồn (`map`, `ws`, `outline`, `sym`, `diff`, `search`)."""
    if args.cmd == "map":
        res: Any = build_repo_map(args.root, focus=args.focus, max_chars=args.max_chars)
        txt = f"# Repo-Map ({res['files_shown']}/{res['files_scanned']} tệp, tiết kiệm {res['saved_pct']}%)\n\n{res['map_text']}"
    elif args.cmd == "ws":
        res = build_workspace_radar(args.root)
        txt = res["radar_text"]
    elif args.cmd == "outline":
        res = outline_file(args.root, args.file)
        txt = res["outline"]
    elif args.cmd == "sym":
        res = extract_symbol(args.root, args.file, args.name)
        txt = res["code"]
    elif args.cmd == "diff":
        res = analyze_diff_impact(args.root, base_ref=args.base, max_chars=args.max_chars)
        txt = res["report_text"]
    else:
        res = compact_code_search(args.root, args.query, max_hits=args.limit)
        txt = res["report_text"]
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else txt)
    return 0 if res.get("ok", True) else 1


def _dispatch(args: argparse.Namespace) -> int:
    """Chuyển tiếp tham số đã phân tích tới các lệnh nghiệp vụ hiện có."""
    if args.cmd in {"map", "ws", "outline", "sym", "diff", "search"}:
        return _dispatch_code_cmd(args)
    if args.cmd == "handoff":
        print(json.dumps(save_handoff(args.project, args.summary, next_steps=args.next, verify_cmd=args.verify), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "brief":
        print(format_session_brief(Path(args.project)) or "(Chưa có ký ức cho dự án này)")
        return 0
    if args.cmd == "mem":
        return mem_main([a for a in args.mem_args if a != "--"])
    if args.cmd == "bundle":
        return _run_skill_script(("skills", "super-quant-ml", "scripts", "ml_bundle_audit.py"), "ml_bundle_audit", args.bundle_args)
    if args.cmd == "ui":
        return _run_skill_script(("skills", "super-frontend-ui", "scripts", "ui_slop_audit.py"), "ui_slop_audit", args.ui_args)
    if args.cmd == "clean":
        res = run_janitor(args.root, tier=args.tier, dormant_days=args.days, include_env=args.include_env, apply=args.apply)
        print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else res["report_text"])
        return 0
    if args.cmd == "check":
        c_argv = ["--root", args.root, "--base", args.base, "--max-lines", str(args.max_lines)]
        for flag, enabled in (("--changed", args.changed), ("--strict", args.strict), ("--json", args.json)):
            if enabled:
                c_argv.append(flag)
        return check_main(c_argv)
    if args.cmd == "init":
        print(json.dumps(init_project(args.template, args.target, name=args.name, apply=args.apply), ensure_ascii=False, indent=2))
        return 0
    d_argv = ["--workspace", args.workspace] if args.workspace else []
    if args.json:
        d_argv.append("--json")
    return doctor_main(d_argv)


def main(argv: list[str] | None = None) -> int:
    """Điểm vào CLI; trả lỗi ngắn gọn và mã thoát khác 0 thay vì traceback."""
    configure_output()
    raw = list(sys.argv[1:] if argv is None else argv)
    if len(raw) > 1 and raw[0] in {"ui", "mem", "bundle"} and raw[1].startswith("-") and raw[1] not in {"--", "-h", "--help"}:
        raw.insert(1, "--")
    args = _build_parser().parse_args(raw)
    try:
        return _dispatch(args)
    except (OSError, ValueError, SyntaxError, sqlite3.Error) as exc:
        message = exc.msg if isinstance(exc, SyntaxError) else str(exc)
        if getattr(args, "json", False) or any("--json" in getattr(args, key, []) for key in ("ui_args", "mem_args", "bundle_args")):
            print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
        else:
            print(f"Lỗi: {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
