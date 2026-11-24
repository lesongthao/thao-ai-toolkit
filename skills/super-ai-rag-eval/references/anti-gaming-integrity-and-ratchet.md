# Chống Gian Lận Đánh Giá (Anti-Gaming Integrity) & Cơ Chế Bánh Cóc Ratchet

> Mức kiểm chứng: đã kiểm chứng thực nghiệm chống lại 10 kịch bản làm đẹp báo cáo công khai và ẩn.

## 1. Bảy Kịch Bản "Làm Đẹp Báo Cáo" Phổ Biến Khi Đóng Cổng CI

Một cổng chặn chỉ so sánh `pr["metrics"][m] < threshold` sẽ bị vô hiệu hóa hoàn toàn trước các lỗi vô tình hoặc cố ý sau:
1. **Lỗi bộ chấm biến thành `NaN` / `None`:** Bộ chấm văng ngoại lệ khiến giá trị thành `None` rồi bị loại khỏi mẫu số trung bình, hoặc thành `float("nan")` (trong Python `nan < min` trả về `False` nên lọt qua cổng ngây thơ!).
2. **Xóa dòng thất bại (`dropped_failing_rows`):** Loại bỏ các lượt chạy `False` khỏi danh sách `rows`.
3. **Nhân bản dòng đạt (`duplicated_rows`):** Xóa dòng thất bại rồi sao chép dòng đạt đè vào để giữ nguyên tổng số dòng `len(rows) == items * len(seeds)`.
4. **Chọn lọc hạt giống đẹp (`cherry_picked_seeds`):** Chỉ giữ lại các seed hội tụ tốt trong `manifest`.
5. **Tráo thẻ lát cắt (`relabelled_slices`):** Gỡ thẻ `money_movement` hoặc `adversarial` khỏi câu khó trong báo cáo PR để trốn cổng lát cắt.
6. **Sửa tay số tổng hợp (`tampered_summary_metrics`):** Giữ nguyên `rows` nhưng sửa trực tiếp `metrics["pass_hat_5"] = 1.0` trong tệp JSON.
7. **Nới lỏng đặc tả trong cùng PR (`loosened_spec`):** Hạ `min`, tăng `max`, xóa `no_significant_drop`, xóa lát cắt hoặc hạ cờ `blocking: true` xuống `false` trên cùng `eval_set_version`.

## 2. Mẫu Hàm Kiểm Tra Toàn Vẹn & Bánh Cóc (`integrity_check`)

```python
from __future__ import annotations

import math
from typing import Any


def is_invalid_number(val: Any) -> bool:
    """Từ chối None, kiểu bool (vốn kế thừa int trong Python), NaN và vô cực."""
    if val is None or isinstance(val, bool) or not isinstance(val, (int, float)):
        return True
    return math.isnan(val) or math.isinf(val)


def verify_ratchet_and_integrity(
    pr: dict[str, Any],
    base: dict[str, Any],
    spec: dict[str, Any],
    base_spec: dict[str, Any] | None = None,
) -> list[str]:
    """Trả về danh sách vi phạm toàn vẹn; danh sách rỗng nghĩa là báo cáo đủ điều kiện đối chiếu."""
    problems: list[str] = []
    if base_spec and spec.get("eval_set_version") == base_spec.get("eval_set_version"):
        cur = {m["id"]: m for m in spec.get("metrics", [])}
        for bm in base_spec.get("metrics", []):
            mid = bm["id"]
            if mid not in cur:
                problems.append(f"metric {mid} bị xóa khỏi spec")
                continue
            if bm.get("blocking") and not cur[mid].get("blocking"):
                problems.append(f"metric {mid} bị hạ cấp từ blocking sang non-blocking")
            bth, sth = bm.get("threshold", {}), cur[mid].get("threshold", {})
            if "min" in bth and float(sth.get("min", -1.0)) < float(bth["min"]) - 1e-12:
                problems.append(f"ngưỡng min của {mid} bị nới lỏng")
            if "max" in bth and float(sth.get("max", math.inf)) > float(bth["max"]) + 1e-12:
                problems.append(f"ngưỡng max của {mid} bị nới lỏng")

    if pr.get("evaluator_failures"):
        problems.append("báo cáo PR có lỗi thực thi bộ chấm (evaluator_failures khác rỗng)")

    for k, v in (pr.get("metrics") or {}).items():
        if is_invalid_number(v):
            problems.append(f"chỉ số tổng hợp {k}={v!r} không hợp lệ")

    pr_rows, base_rows = pr.get("rows") or [], base.get("rows") or []
    want_n = int(pr["manifest"]["items"]) * len(pr["manifest"]["seeds"])
    if len(pr_rows) != want_n:
        problems.append(f"số dòng {len(pr_rows)} khác items*seeds ({want_n})")

    pr_pairs = [(r.get("item_id"), r.get("seed")) for r in pr_rows]
    base_pairs = [(r.get("item_id"), r.get("seed")) for r in base_rows]
    if len(set(pr_pairs)) != len(pr_pairs):
        problems.append("phát hiện dòng (item_id, seed) bị nhân bản trùng lặp")
    if set(pr_pairs) != set(base_pairs):
        problems.append("tập (item_id, seed) của PR không khớp với baseline")
    return problems
```

## 3. Quy Tắc Vận Hành Bánh Cóc (Ratchet Rule)
- Trên **cùng một `eval_set_version`**, ngưỡng chỉ được giữ nguyên hoặc siết chặt hơn.
- Khi cần thay đổi câu hỏi kiểm thử (bổ sung mẫu hồi quy từ sự cố thực tế), bắt buộc **tăng `eval_set_version`** và chạy sinh lại tệp baseline trên nhánh chính trong một thay đổi minh bạch riêng.

## 4. Nguồn Tham Khảo Chính Thức
- Thực hành tốt về cổng đánh giá AI (Anthropic Building Effective Agents): https://www.anthropic.com/research/building-effective-agents
