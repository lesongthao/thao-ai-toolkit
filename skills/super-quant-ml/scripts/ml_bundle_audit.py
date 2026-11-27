"""Kiểm toán tất định chống rò rỉ dữ liệu ML (`split`) và đối chiếu toàn vẹn CRC/SHA-256 gói Colab (`bundle`).

Chạy độc lập 100% Python 3.12 stdlib:
    python -X utf8 -B skills/super-quant-ml/scripts/ml_bundle_audit.py split --input <csv|jsonl> --split-col split [--group-col clip_id] [--time-col timestamp] [--json]
    python -X utf8 -B skills/super-quant-ml/scripts/ml_bundle_audit.py bundle --target <zip|dir> [--workspace .] [--expect-sha rel=sha256 ...] [--json]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

SENSITIVE_RELS = (".env", "auth.json")
SENSITIVE_EXTS = (".pem", ".key", ".p12", ".pfx")


def _configure_stdio() -> None:
    """Bảo đảm xuất UTF-8 an toàn trên Windows console."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _load_records(path: Path) -> list[dict[str, str]]:
    """Đọc bảng mẫu từ CSV hoặc JSONL thành danh sách từ điển chuẩn hóa."""
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu: {path}")
    low = path.suffix.lower()
    if low == ".jsonl":
        records: list[dict[str, str]] = []
        for idx, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
            clean = line.strip()
            if not clean:
                continue
            obj = json.loads(clean)
            if not isinstance(obj, dict):
                raise ValueError(f"Dòng {idx} trong JSONL không phải JSON object.")
            records.append({str(k): "" if v is None else str(v) for k, v in obj.items()})
        return records
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return [{str(k): "" if v is None else str(v) for k, v in row.items()} for row in csv.DictReader(fh)]


def _parse_time_val(raw: str) -> float | str:
    """Chuyển chuỗi thời gian sang số thực (nếu có thể) hoặc chuỗi ISO-8601 để so sánh thứ tự."""
    txt = raw.strip()
    try:
        return float(txt)
    except ValueError:
        return txt


def audit_splits(
    input_path: Path,
    split_col: str = "split",
    group_col: str = "",
    time_col: str = "",
    label_col: str = "",
) -> dict[str, Any]:
    """Kiểm tra toán học rò rỉ nhóm (`Group Overlap`) và rò rỉ tương lai (`Temporal Ordering`)."""
    rows = _load_records(input_path.expanduser().resolve())
    if not rows:
        raise ValueError("Tệp dữ liệu kiểm toán rỗng.")
    if split_col not in rows[0]:
        raise ValueError(f"Thiếu cột `{split_col}` trong dữ liệu.")

    by_split_groups: dict[str, set[str]] = {}
    by_split_times: dict[str, list[Any]] = {}
    counts: dict[str, int] = {}
    label_dist: dict[str, dict[str, int]] = {}
    for row in rows:
        sp = row.get(split_col, "").strip().lower() or "unknown"
        counts[sp] = counts.get(sp, 0) + 1
        if group_col and row.get(group_col, "").strip():
            by_split_groups.setdefault(sp, set()).add(row[group_col].strip())
        if time_col and row.get(time_col, "").strip():
            by_split_times.setdefault(sp, []).append(_parse_time_val(row[time_col]))
        if label_col:
            lb = row.get(label_col, "").strip() or "missing"
            label_dist.setdefault(sp, {})[lb] = label_dist.get(sp, {}).get(lb, 0) + 1

    errors: list[str] = []
    if group_col:
        names = sorted(by_split_groups)
        for i, s1 in enumerate(names):
            for s2 in names[i + 1 :]:
                overlap = sorted(by_split_groups[s1] & by_split_groups[s2])
                if overlap:
                    errors.append(f"Rò rỉ nhóm `{group_col}` giữa {s1} và {s2}: {len(overlap)} trùng ({', '.join(overlap[:5])})")

    if time_col and "train" in by_split_times:
        max_train = max(by_split_times["train"])
        for later in ("val", "valid", "validation", "test"):
            if later in by_split_times and by_split_times[later]:
                min_later = min(by_split_times[later])
                if type(max_train) is type(min_later) and max_train > min_later:
                    errors.append(f"Rò rỉ tương lai `{time_col}`: max(train)={max_train} > min({later})={min_later}")

    return {
        "ok": not errors,
        "total_rows": len(rows),
        "split_counts": counts,
        "label_distribution": label_dist,
        "errors": errors,
    }


def _hash_zip_target(target: Path) -> tuple[dict[str, str], list[str]]:
    """Kiểm tra CRC32 và tính SHA-256 từng tệp bên trong tệp nén `.zip`."""
    hashes: dict[str, str] = {}
    errors: list[str] = []
    with zipfile.ZipFile(target, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            errors.append(f"Hỏng kiểm tra CRC32 trong ZIP tại mục `{bad}`")
        for info in zf.infolist():
            if info.is_dir():
                continue
            rel = info.filename.strip().replace("\\", "/")
            while rel.startswith("./"):
                rel = rel[2:]
            if rel.startswith("/") or ".." in rel.split("/"):
                errors.append(f"Đường dẫn thoát thư mục nguy hiểm trong ZIP: {info.filename}")
                continue
            data = zf.read(info.filename)
            hashes[rel] = hashlib.sha256(data).hexdigest()
    return hashes, errors


def _hash_dir_target(target: Path) -> dict[str, str]:
    """Tính SHA-256 toàn bộ tệp thông thường trong thư mục gói bàn giao."""
    hashes: dict[str, str] = {}
    for fp in sorted(target.rglob("*")):
        if fp.is_symlink() or not fp.is_file():
            continue
        rel = fp.relative_to(target).as_posix()
        hashes[rel] = hashlib.sha256(fp.read_bytes()).hexdigest()
    return hashes


def audit_bundle(
    target_path: Path,
    workspace_dir: Path | None = None,
    expect_shas: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Kiểm toán toàn vẹn gói ZIP/thư mục Colab: CRC32, SHA-256, chống `.env` lọt gói và đối khớp workspace."""
    target = target_path.expanduser().resolve()
    if not target.exists():
        raise FileNotFoundError(f"Không tìm thấy gói kiểm toán: {target}")

    errors: list[str] = []
    if target.is_file() and target.suffix.lower() == ".zip":
        hashes, zip_errs = _hash_zip_target(target)
        errors.extend(zip_errs)
    elif target.is_dir():
        hashes = _hash_dir_target(target)
    else:
        hashes = {target.name: hashlib.sha256(target.read_bytes()).hexdigest()}

    for rel in sorted(hashes):
        low = Path(rel).name.lower()
        if low.startswith(".env") and low != ".env.example":
            errors.append(f"Lộ tệp môi trường nhạy cảm trong gói: {rel}")
        elif low in SENSITIVE_RELS or low.endswith(SENSITIVE_EXTS):
            errors.append(f"Lộ khóa bí mật trong gói: {rel}")

    if expect_shas:
        for rel, expected in expect_shas.items():
            clean = rel.replace("\\", "/")
            actual = hashes.get(clean)
            if actual is None:
                errors.append(f"Thiếu tệp khóa SHA bắt buộc trong gói: {clean}")
            elif actual.lower() != expected.strip().lower():
                errors.append(f"Sai lệch SHA-256 tại `{clean}`: thực={actual[:12]} != chuẩn={expected[:12]}")

    mismatches: list[str] = []
    if workspace_dir is not None:
        ws = workspace_dir.expanduser().resolve()
        for rel, b_sha in sorted(hashes.items()):
            ws_file = ws / rel
            if ws_file.is_file():
                w_sha = hashlib.sha256(ws_file.read_bytes()).hexdigest()
                if w_sha != b_sha:
                    mismatches.append(rel)
                    errors.append(f"Sai lệch nội dung với workspace tại `{rel}`")

    return {"ok": not errors, "target": str(target), "file_count": len(hashes), "sha256_manifest": hashes, "mismatches": mismatches, "errors": errors}


def _parse_expect_pairs(raw_items: list[str]) -> dict[str, str]:
    """Phân tách danh sách tham số `duong_dan=sha256`."""
    out: dict[str, str] = {}
    for item in raw_items:
        if "=" not in item:
            raise ValueError(f"Tham số `--expect-sha` phải có dạng path=sha256: {item}")
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh kiểm toán dữ liệu ML và gói bàn giao ZIP/SHA-256."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("split", help="Kiểm tra rò rỉ nhóm & thời gian trên tập train/val/test")
    ps.add_argument("--input", type=Path, required=True)
    ps.add_argument("--split-col", default="split")
    ps.add_argument("--group-col", default="")
    ps.add_argument("--time-col", default="")
    ps.add_argument("--label-col", default="")
    ps.add_argument("--json", action="store_true")

    pb = sub.add_parser("bundle", help="Kiểm tra CRC32, bí mật và SHA-256 gói ZIP/thư mục")
    pb.add_argument("--target", type=Path, required=True)
    pb.add_argument("--workspace", type=Path, default=None)
    pb.add_argument("--expect-sha", nargs="*", default=[])
    pb.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "split":
        res: Any = audit_splits(args.input, args.split_col, args.group_col, args.time_col, args.label_col)
    else:
        res = audit_bundle(args.target, workspace_dir=args.workspace, expect_shas=_parse_expect_pairs(args.expect_sha))
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "ĐẠT" if res["ok"] else "CHƯA ĐẠT"
        print(f"ML/Bundle Audit ({args.cmd}) {status}")
        for err in res["errors"]:
            print(f"  [LỖI] {err}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
