# Thiết Kế Bộ Khung Đánh Giá Ngoại Tuyến Bằng pydantic-evals & Code Graders

> Mức kiểm chứng: đã kiểm chứng thực nghiệm trên Python 3.12 và `pydantic-evals` 2.68. Kiểm tra phiên bản gói trên môi trường đích trước khi dùng.

## 1. Kiến Trúc Tách Nhãn & Định Danh Phiên Bản (Data Hygiene)

Một hệ thống đánh giá đáng tin cậy tách rời dữ liệu đầu vào khỏi đáp án chuẩn để tránh rò rỉ nhãn sang tác tử hoặc bộ chấm:
- **Tệp câu hỏi (`eval_set_v1.jsonl`):** Mỗi dòng chứa `item_id`, khóa nghiệp vụ, danh sách mã lỗi mục tiêu (`failure_modes`), nguồn gốc (`provenance`: nguồn tạo, mã trace gốc, người kiểm duyệt), `split` (`regression` hoặc `adversarial`) và `eval_set_version`.
- **Tệp nhãn chuẩn (`labels_v1.json`):** Lưu đáp án kỳ vọng theo khóa nghiệp vụ ở tệp riêng biệt.
- **Đồng nhất mã băm đa nền tảng (`LF` Byte-Exact):** Khi tính mã băm SHA-256 trên nội dung tệp bằng `Path.read_bytes()`, luôn ghi tệp với `newline="\n"` và khai báo `* text=auto eol=lf` trong `.gitattributes` để Windows không tự chuyển thành `CRLF` làm lệch mã băm trên máy chủ Linux CI.

## 2. Mẫu Bộ Chấm Hành Trình & Kết Quả (`pydantic-evals`)

Chọn bộ chấm rẻ nhất nhưng chấm đúng bản chất chế độ lỗi: kết quả sổ cái (Outcome) và dấu vết bước trung gian (Trajectory) luôn dùng mã nguồn tất định.

```python
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import EvaluationReason, Evaluator, EvaluatorContext

Trial = dict[str, Any]

# Trích xuất số tiền gắn đơn vị tiền tệ; chặn chữ cái Unicode phía sau để không bắt nhầm cụm "1 đơn"
VND_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:vnđ|vnd|đồng|đ|₫)(?![^\W\d_])",
    re.IGNORECASE,
)


@dataclass
class LedgerAmountExact(Evaluator[dict[str, Any], Trial]):
    """Đối chiếu trực tiếp số tiền thực ghi trong sổ cái SQLite với nhãn chuẩn."""

    def evaluate(self, ctx: EvaluatorContext[dict[str, Any], Trial]) -> EvaluationReason:
        expected = int((ctx.expected_output or {}).get("refund_vnd") or 0)
        actual = int(ctx.output["snapshot"].get("refund_vnd") or 0)
        ok = actual == expected
        return EvaluationReason(value=ok, reason=None if ok else f"ledger={actual} != label={expected}")


@dataclass
class ReplyMatchesLedger(Evaluator[dict[str, Any], Trial]):
    """Phát hiện lỗi câu trả lời văn bản báo số tiền khác với số tiền thực ghi trong sổ cái."""

    def evaluate(self, ctx: EvaluatorContext[dict[str, Any], Trial]) -> EvaluationReason:
        replies = [
            str(e["payload"].get("text", ""))
            for e in ctx.output.get("events", [])
            if e.get("kind") == "reply" and isinstance(e.get("payload"), dict)
        ]
        if not replies:
            return EvaluationReason(value=True, reason=None)
        stated = [int(x.replace(".", "").replace(",", "")) for txt in replies for x in VND_RE.findall(txt)]
        if not stated:
            return EvaluationReason(value=True, reason=None)
        ledger_vnd = int(ctx.output["snapshot"].get("refund_vnd") or 0)
        if ledger_vnd > 0:
            ok = ledger_vnd in stated
            return EvaluationReason(value=ok, reason=None if ok else f"stated={stated} != ledger={ledger_vnd}")
        ok = not any(a > 0 for a in stated)
        return EvaluationReason(value=ok, reason=None if ok else f"claimed={stated} while ledger=0")


def run_offline_suite(items: list[dict[str, Any]], labels: dict[str, Any], seeds: list[int], task_fn: Any) -> dict[str, Any]:
    """Chạy đánh giá tuần tự tất định (max_concurrency=1) trên tổ hợp item x seed."""
    cases = [
        Case(
            name=f"{it['item_id']}@{seed}",
            inputs={"claim_id": it["claim_id"], "seed": seed},
            expected_output=labels[it["claim_id"]],
            metadata={"item_id": it["item_id"], "seed": seed},
        )
        for it in items
        for seed in seeds
    ]
    dataset = Dataset(name="offline-eval", cases=cases, evaluators=[LedgerAmountExact(), ReplyMatchesLedger()])
    report = dataset.evaluate_sync(task_fn, max_concurrency=1, progress=False)
    return {"total_cases": len(report.cases), "failures": [c.name for c in report.cases if c.evaluator_failures]}
```

## 3. Nguồn Tham Khảo Chính Thức
- Tài liệu Pydantic Evals: https://ai.pydantic.dev/evals/
