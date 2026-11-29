"""Bộ dọn rác & kiểm toán đồ thừa 3 tầng (`cache`, `build`, `dormant`, `deadcode`) có khóa bảo vệ Git `ls-files`."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

try:
    from .common import configure_output, inside, reject_symlinks
    from .deadcode_scan import scan_deadcode
    from .path_safety import is_link, is_sensitive, project_root
except ImportError:
    from common import configure_output, inside, reject_symlinks
    from deadcode_scan import scan_deadcode
    from path_safety import is_link, is_sensitive, project_root

SAFE_CACHE_DIRS = {
    "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".vite",
    ".parcel-cache", ".turbo", ".upgrade-backups", ".sync-backups", ".runs", ".audit",
}
SAFE_CACHE_EXTS = {".pyc", ".pyo", ".tmp"}
BUILD_ARTIFACT_DIRS = {"out", "dist", "build", ".next", ".nuxt", "coverage"}
HEAVY_ENV_DIRS = {".venv", "venv", "node_modules", ".pio", "target"}
PROTECTED_DIRS = {".git", ".agents", "vendor"}
VALID_TIERS = ("all", "cache", "build", "dormant", "deadcode")


def _dir_stats(path: Path) -> tuple[int, int]:
    """Tính tổng dung lượng byte và số tệp bên trong thư mục (bỏ qua symlink)."""
    total_bytes, count = 0, 0
    for dirpath, dirs, filenames in os.walk(path, topdown=True, followlinks=False):
        dirs[:] = [d for d in dirs if not is_link(Path(dirpath, d))]
        base = Path(dirpath)
        for fname in filenames:
            fp = base / fname
            if not fp.is_symlink():
                try:
                    total_bytes += fp.stat().st_size
                    count += 1
                except OSError:
                    pass
    return total_bytes, count


def _find_git_root(target: Path, boundary: Path) -> Path | None:
    """Tìm thư mục gốc `.git` bao quanh `target` để kiểm tra tệp được Git quản lý."""
    curr = target if target.is_dir() else target.parent
    bound = boundary.resolve()
    for candidate in (curr.resolve(), *curr.resolve().parents):
        if (candidate / ".git").exists():
            return candidate
        if candidate == bound and not (bound / ".git").exists():
            pass
    return None


def _is_safe_to_delete(target: Path, root: Path) -> tuple[bool, str]:
    """Xác minh đường dẫn nằm trong `root`, không phải symlink/bí mật và chứa 0 tệp Git tracked."""
    try:
        reject_symlinks(target)
        res_target, res_root = target.resolve(), root.resolve()
    except (OSError, ValueError) as exc:
        return False, str(exc)
    if res_target == res_root or not inside(res_target, res_root):
        return False, "ngoài phạm vi thư mục gốc"
    rel_parts = res_target.relative_to(res_root).parts
    if is_sensitive(res_target) or any(p.casefold() in PROTECTED_DIRS for p in rel_parts):
        return False, "đường dẫn được bảo vệ"
    if target.is_dir() and _has_protected_content(target):
        return False, "chứa tệp riêng tư, kho Git hoặc liên kết cần giữ lại"

    git_root = _find_git_root(res_target, res_root)
    if git_root is not None:
        rel_git = res_target.relative_to(git_root).as_posix()
        try:
            proc = subprocess.run(
                ["git", "-C", str(git_root), "ls-files", "--", rel_git],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5, check=False,
            )
            if proc.returncode != 0:
                return False, "không xác minh được trạng thái Git"
            if proc.stdout.strip():
                return False, "chứa tệp đang được Git quản lý (tracked)"
        except (OSError, subprocess.TimeoutExpired):
            return False, "lỗi gọi git ls-files"
    return True, "ok"


def _has_protected_content(target: Path) -> bool:
    """Chỉ xét tên và loại mục, không đọc nội dung riêng tư trong thư mục định xóa."""
    for dirpath, dirs, files in os.walk(target, followlinks=False):
        for name in (*dirs, *files):
            item = Path(dirpath, name)
            if is_link(item) or is_sensitive(item) or name.casefold() in PROTECTED_DIRS:
                return True
    return False


def _project_last_active_ts(proj_dir: Path) -> float:
    """Ước tính thời điểm hoạt động gần nhất của dự án từ Git commit và tệp mã nguồn trực tiếp."""
    latest = 0.0
    if (proj_dir / ".git").exists():
        try:
            proc = subprocess.run(
                ["git", "-C", str(proj_dir), "log", "-1", "--format=%ct"],
                capture_output=True, text=True, timeout=4, check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip().isdigit():
                latest = max(latest, float(proc.stdout.strip()))
        except (OSError, subprocess.TimeoutExpired):
            pass
    skip_all = SAFE_CACHE_DIRS | BUILD_ARTIFACT_DIRS | HEAVY_ENV_DIRS | PROTECTED_DIRS
    for entry in proj_dir.iterdir():
        if entry.name in skip_all or entry.is_symlink():
            continue
        try:
            latest = max(latest, entry.stat().st_mtime)
        except OSError:
            pass
    return latest


def scan_workspace_bloat(
    root_dir: str | Path, dormant_days: int = 14, min_dormant_bytes: int = 5 * 1024 * 1024
) -> dict[str, list[dict[str, Any]]]:
    """Quét nhanh toàn bộ bộ đệm (`cache`), thư mục bản dựng (`build`) và môi trường ngủ đông (`dormant`)."""
    root = project_root(root_dir)
    now = time.time()
    cache_items: list[dict[str, Any]] = []
    build_items: list[dict[str, Any]] = []
    dormant_items: list[dict[str, Any]] = []
    active_cache: dict[Path, float] = {}

    for dirpath, dirs, filenames in os.walk(root, topdown=True, followlinks=False):
        base = Path(dirpath)
        kept_dirs: list[str] = []
        for d in sorted(dirs):
            dp = base / d
            if d.casefold() in PROTECTED_DIRS or is_link(dp) or is_sensitive(dp):
                continue
            rel = dp.relative_to(root).as_posix()
            if d in SAFE_CACHE_DIRS:
                sz, cnt = _dir_stats(dp)
                if cnt > 0 or dp.is_dir():
                    cache_items.append({"path": str(dp), "rel": rel, "bytes": sz, "files": cnt})
                continue
            if d in BUILD_ARTIFACT_DIRS:
                sz, cnt = _dir_stats(dp)
                build_items.append({"path": str(dp), "rel": rel, "bytes": sz, "files": cnt})
                continue
            if d in HEAVY_ENV_DIRS:
                sz, cnt = _dir_stats(dp)
                if sz >= min_dormant_bytes:
                    if base not in active_cache:
                        active_cache[base] = _project_last_active_ts(base)
                    last_ts = active_cache[base]
                    age_days = round((now - last_ts) / 86400.0, 1) if last_ts > 0 else 999.0
                    if age_days >= dormant_days:
                        dormant_items.append({"path": str(dp), "rel": rel, "bytes": sz, "files": cnt, "age_days": age_days})
                continue
            kept_dirs.append(d)
        dirs[:] = kept_dirs

        for fname in sorted(filenames):
            fp = base / fname
            if fp.suffix.lower() in SAFE_CACHE_EXTS and not fp.is_symlink():
                try:
                    cache_items.append({"path": str(fp), "rel": fp.relative_to(root).as_posix(), "bytes": fp.stat().st_size, "files": 1})
                except OSError:
                    pass

    cache_items.sort(key=lambda x: -int(x["bytes"]))
    build_items.sort(key=lambda x: -int(x["bytes"]))
    dormant_items.sort(key=lambda x: -int(x["bytes"]))
    return {"cache": cache_items, "build": build_items, "dormant": dormant_items}


def _apply_deletions(items: list[dict[str, Any]], root: Path) -> tuple[int, list[str], list[str]]:
    """Thực hiện xóa các mục đã qua cổng kiểm tra an toàn Git `ls-files`."""
    freed = 0
    deleted: list[str] = []
    blocked: list[str] = []
    for item in items:
        target = Path(item["path"])
        if not target.exists():
            continue
        safe, reason = _is_safe_to_delete(target, root)
        if not safe:
            blocked.append(f"{item['rel']} ({reason})")
            continue
        try:
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
            freed += int(item["bytes"])
            deleted.append(str(item["rel"]))
        except OSError as exc:
            blocked.append(f"{item['rel']} ({exc})")
    return freed, deleted, blocked


def _format_report(res: dict[str, Any]) -> str:
    """Định dạng bảng tóm tắt tiếng Việt cô đọng cho người dùng."""
    lines = [f"# Báo cáo Dọn Rác & Đồ Thừa (`mode={res['mode']}`, `tier={res['tier']}`) — {res['root']}"]
    for key, label in (("cache", "Tầng 1 · Bộ đệm an toàn"), ("build", "Tầng 2a · Bản dựng (out/dist/build)"), ("dormant", "Tầng 2b · Môi trường ngủ đông")):
        sec = res["tiers"].get(key)
        if sec is None:
            continue
        mb = sec["total_bytes"] / (1024 * 1024)
        lines.append(f"- **{label}:** `{mb:.2f} MB` ({len(sec['items'])} mục)")
        for it in sec["items"][:6]:
            age = f", {it['age_days']} ngày chưa chạm" if "age_days" in it else ""
            lines.append(f"  * `{it['rel']}`: {it['bytes'] / (1024 * 1024):.2f} MB ({it['files']} tệp{age})")
    dc = res.get("deadcode")
    if dc is not None:
        lines.append(
            f"- **Tầng 3 · Radar mã/tệp thừa (chỉ báo cáo):** `{len(dc['orphan_files'])}` module mồ côi, "
            f"`{len(dc['clutter_files'])}` tệp vá tạm/handoff cũ, `{len(dc['unused_deps'])}` gói nghi thừa"
        )
        for cat, title in (("orphan_files", "Module mồ côi"), ("clutter_files", "Tệp vá/handoff thừa"), ("unused_deps", "Gói khai báo chưa dùng")):
            if dc[cat]:
                lines.append(f"  * {title}: " + ", ".join(f"`{x}`" for x in dc[cat][:6]))
    if res["mode"] == "apply":
        lines.append(f"\n=> ĐÃ GIẢI PHÓNG: `{res['freed_mb']} MB` ({len(res['deleted'])} mục xóa, {len(res['blocked'])} mục giữ lại an toàn).")
    return "\n".join(lines)


def run_janitor(
    root_dir: str | Path,
    tier: str = "all",
    dormant_days: int = 14,
    include_env: bool = False,
    apply: bool = False,
    min_dormant_bytes: int = 5 * 1024 * 1024,
) -> dict[str, Any]:
    """Chạy kiểm toán 3 tầng (mặc định `dry-run`) hoặc dọn dẹp phẫu thuật tầng chỉ định khi bật `apply=True`."""
    if tier not in VALID_TIERS:
        raise ValueError(f"Tầng không hợp lệ: {tier}. Chọn: {', '.join(VALID_TIERS)}.")
    if apply and tier in {"all", "deadcode"}:
        raise ValueError("Khi bật `--apply`, phải chỉ định rõ `--tier cache`, `--tier build` hoặc `--tier dormant --include-env`.")
    if apply and tier == "dormant" and not include_env:
        raise ValueError("Dọn môi trường ngủ đông (`.venv`/`node_modules`) yêu cầu bật thêm cờ `--include-env`.")

    root = project_root(root_dir)
    bloat = scan_workspace_bloat(root, dormant_days=dormant_days, min_dormant_bytes=min_dormant_bytes) if tier != "deadcode" else {}
    tiers_out: dict[str, Any] = {}
    for k in ("cache", "build", "dormant"):
        if tier in {"all", k}:
            items = bloat.get(k, [])
            tiers_out[k] = {"total_bytes": sum(int(i["bytes"]) for i in items), "items": items}
    dead = scan_deadcode(root) if tier in {"all", "deadcode"} else None

    freed_b, deleted, blocked = (0, [], [])
    if apply:
        freed_b, deleted, blocked = _apply_deletions(tiers_out[tier]["items"], root)
    res: dict[str, Any] = {
        "ok": True, "root": str(root), "tier": tier, "mode": "apply" if apply else "dry-run",
        "tiers": tiers_out, "deadcode": dead,
        "freed_bytes": freed_b, "freed_mb": round(freed_b / (1024 * 1024), 2),
        "deleted": deleted, "blocked": blocked,
    }
    res["report_text"] = _format_report(res)
    return res


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh cho công cụ dọn rác 3 tầng `janitor.py` / `tk.py clean`."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."), help="Thư mục dự án hoặc không gian mẹ cần quét")
    parser.add_argument("--tier", choices=VALID_TIERS, default="all", help="Tầng quét/dọn (mặc định: all)")
    parser.add_argument("--days", type=int, default=14, help="Số ngày không chạm để tính là môi trường ngủ đông")
    parser.add_argument("--include-env", action="store_true", help="Xác nhận cho phép xóa .venv/node_modules ngủ đông khi --apply")
    parser.add_argument("--apply", action="store_true", help="Thực thi xóa thật (chỉ áp dụng cho cache, build, hoặc dormant)")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    args = parser.parse_args(argv)
    res = run_janitor(args.root, tier=args.tier, dormant_days=args.days, include_env=args.include_env, apply=args.apply)
    print(json.dumps(res, ensure_ascii=False, indent=2) if args.json else res["report_text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
