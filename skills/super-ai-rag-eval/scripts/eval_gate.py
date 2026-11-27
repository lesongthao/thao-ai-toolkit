"""Kiểm toán chất lượng bộ câu thử Eval và đối chiếu thống kê LLM Judge (0 phụ thuộc ngoài).

Chạy độc lập Python 3.12 stdlib:
    python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py dataset --input eval/benchmark.csv [--min-hard 3]
    python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py compare --run-a eval/run-1.csv --run-b eval/run-2.csv [--pass-col pass]
    python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py kappa --input eval/judge_cal.csv --human-col human --judge-col judge
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import sys
from pathlib import Path
from typing import Any

MOCK_TEXT_RE = re.compile(r"\[(?:mock|giả)\]|câu trả lời giả|chưa nối model", re.IGNORECASE)


def _configure_stdio() -> None:
    """Bảo đảm luồng xuất UTF-8 trên Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _read_rows(path: Path) -> list[dict[str, str]]:
    """Đọc tệp CSV hoặc JSONL thành danh sách bản ghi phẳng."""
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp eval: {path}")
    if path.suffix.lower() == ".jsonl":
        out: list[dict[str, str]] = []
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            clean = line.strip()
            if clean:
                obj = json.loads(clean)
                out.append({str(k): "" if v is None else str(v) for k, v in obj.items()})
        return out
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return [{str(k): "" if v is None else str(v) for k, v in row.items()} for row in csv.DictReader(fh)]


def wilson_ci(successes: int, total: int, z: float = 1.959964) -> tuple[float, float]:
    """Tính khoảng tin cậy Wilson 95% chính xác cả khi mẫu nhỏ hoặc tỷ lệ sát 0/1."""
    if total <= 0:
        return 0.0, 0.0
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return round(max(0.0, center - half), 4), round(min(1.0, center + half), 4)


def audit_dataset_and_runs(
    input_path: Path,
    id_col: str = "id",
    type_col: str = "type",
    min_hard: int = 1,
) -> dict[str, Any]:
    """Kiểm tra trùng ID, thiếu phân loại khó/từ chối và phát hiện kết quả giả lập `mock` lọt vào báo cáo."""
    rows = _read_rows(input_path.expanduser().resolve())
    if not rows:
        raise ValueError("Tệp eval rỗng.")

    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    type_counts: dict[str, int] = {}
    mock_rows = 0

    for idx, row in enumerate(rows, start=1):
        rid = row.get(id_col, "").strip()
        if not rid:
            errors.append(f"Dòng {idx}: thiếu mã định danh `{id_col}`.")
        elif rid in seen_ids:
            errors.append(f"Dòng {idx}: trùng mã định danh `{rid}`.")
        else:
            seen_ids.add(rid)

        rtype = row.get(type_col, "").strip().lower()
        if rtype:
            type_counts[rtype] = type_counts.get(rtype, 0) + 1

        joined = " ".join(row.values())
        tok_raw = row.get("tokens", "").strip()
        is_zero_tok = tok_raw != "" and tok_raw in {"0", "0.0"}
        if MOCK_TEXT_RE.search(joined) or is_zero_tok:
            mock_rows += 1

    hard_cnt = sum(type_counts.get(k, 0) for k in ("kho", "khó", "hard", "tu_choi", "refusal"))
    if type_counts and hard_cnt < min_hard:
        warnings.append(f"Số ca khó/từ chối thấp ({hard_cnt} < {min_hard}); dễ lệch lạc quan đánh giá.")
    if mock_rows > 0:
        errors.append(f"Phát hiện {mock_rows} dòng có dấu hiệu chạy giả (`mock` / `tokens=0`); không được tính là eval thật.")

    return {"ok": not errors, "total_rows": len(rows), "type_counts": type_counts, "mock_rows": mock_rows, "errors": errors, "warnings": warnings}


def _to_binary_map(rows: list[dict[str, str]], id_col: str, pass_col: str) -> dict[str, int]:
    """Chuyển danh sách kết quả đánh giá thành bản đồ `{id: 0|1}`."""
    out: dict[str, int] = {}
    for row in rows:
        rid = row.get(id_col, "").strip()
        val = row.get(pass_col, "").strip().lower()
        if not rid:
            continue
        if val in {"1", "true", "pass", "yes"}:
            out[rid] = 1
        elif val in {"0", "false", "fail", "no"}:
            out[rid] = 0
        else:
            raise ValueError(f"Giá trị `{pass_col}` không hợp lệ ở `{rid}`: {val!r}")
    return out


def compare_runs_bootstrap(
    run_a: Path, run_b: Path, id_col: str = "id", pass_col: str = "pass", n_resamples: int = 2000, seed: int = 42
) -> dict[str, Any]:
    """So sánh hai lượt chạy theo từng cặp ID bằng Paired Bootstrap + Wilson 95% CI."""
    map_a = _to_binary_map(_read_rows(run_a.expanduser().resolve()), id_col, pass_col)
    map_b = _to_binary_map(_read_rows(run_b.expanduser().resolve()), id_col, pass_col)
    common = sorted(set(map_a) & set(map_b))
    if not common:
        raise ValueError("Hai tệp lượt chạy không có ID giao nhau.")

    a_vals = [map_a[k] for k in common]
    b_vals = [map_b[k] for k in common]
    n = len(common)
    rate_a, rate_b = sum(a_vals) / n, sum(b_vals) / n
    delta = rate_b - rate_a

    rng = random.Random(seed)
    deltas = []
    for _ in range(max(200, n_resamples)):
        idxs = [rng.randrange(n) for _ in range(n)]
        deltas.append((sum(b_vals[i] for i in idxs) - sum(a_vals[i] for i in idxs)) / n)
    deltas.sort()
    ci_lo = round(deltas[int(0.025 * len(deltas))], 4)
    ci_hi = round(deltas[min(len(deltas) - 1, int(0.975 * len(deltas)))], 4)

    return {
        "ok": True, "paired_n": n,
        "run_a_pass_rate": round(rate_a, 4), "run_a_wilson_95ci": wilson_ci(sum(a_vals), n),
        "run_b_pass_rate": round(rate_b, 4), "run_b_wilson_95ci": wilson_ci(sum(b_vals), n),
        "delta_b_minus_a": round(delta, 4), "bootstrap_delta_95ci": (ci_lo, ci_hi),
        "significant_improvement": ci_lo > 0.0,
    }


def compute_cohens_kappa(input_path: Path, human_col: str = "human", judge_col: str = "judge") -> dict[str, Any]:
    """Tính Cohen's Kappa, Precision và Recall của LLM Judge đối chiếu nhãn chuẩn con người."""
    rows = _read_rows(input_path.expanduser().resolve())
    if not rows:
        raise ValueError("Tệp hiệu chuẩn Judge rỗng.")
    tp = fp = fn = tn = 0
    for row in rows:
        h = 1 if row.get(human_col, "").strip().lower() in {"1", "true", "pass", "yes"} else 0
        j = 1 if row.get(judge_col, "").strip().lower() in {"1", "true", "pass", "yes"} else 0
        if h == 1 and j == 1:
            tp += 1
        elif h == 0 and j == 1:
            fp += 1
        elif h == 1 and j == 0:
            fn += 1
        else:
            tn += 1
    n = tp + fp + fn + tn
    po = (tp + tn) / n
    pe = (((tp + fn) / n) * ((tp + fp) / n)) + (((fp + tn) / n) * ((fn + tn) / n))
    kappa = (po - pe) / (1.0 - pe) if abs(1.0 - pe) > 1e-12 else 0.0
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    calibrated = kappa >= 0.6 and prec >= 0.8 and rec >= 0.7
    return {"ok": calibrated, "n": n, "kappa": round(kappa, 4), "precision": round(prec, 4), "recall": round(rec, 4), "calibrated": calibrated}


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh kiểm định dữ liệu Eval, Paired Bootstrap và Cohen's Kappa."""
    _configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    pd = sub.add_parser("dataset", help="Kiểm tra chất lượng bộ câu thử và chặn dữ liệu mock")
    pd.add_argument("--input", type=Path, required=True)
    pd.add_argument("--id-col", default="id")
    pd.add_argument("--type-col", default="type")
    pd.add_argument("--min-hard", type=int, default=1)
    pd.add_argument("--json", action="store_true")

    pc = sub.add_parser("compare", help="So sánh Paired Bootstrap giữa 2 lượt chạy")
    pc.add_argument("--run-a", type=Path, required=True)
    pc.add_argument("--run-b", type=Path, required=True)
    pc.add_argument("--id-col", default="id")
    pc.add_argument("--pass-col", default="pass")
    pc.add_argument("--json", action="store_true")

    pk = sub.add_parser("kappa", help="Tính Cohen's Kappa, Precision, Recall cho LLM Judge")
    pk.add_argument("--input", type=Path, required=True)
    pk.add_argument("--human-col", default="human")
    pk.add_argument("--judge-col", default="judge")
    pk.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "dataset":
        res: Any = audit_dataset_and_runs(args.input, args.id_col, args.type_col, args.min_hard)
    elif args.cmd == "compare":
        res = compare_runs_bootstrap(args.run_a, args.run_b, args.id_col, args.pass_col)
    else:
        res = compute_cohens_kappa(args.input, args.human_col, args.judge_col)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
