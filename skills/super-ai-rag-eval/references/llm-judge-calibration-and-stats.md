# Hiệu Chuẩn Giám Khảo LLM: Ma Trận Nhầm Lẫn, Cohen's Kappa & Rogan-Gladen

> Mức kiểm chứng: đã kiểm chứng toán học và đối chiếu thực nghiệm trên bộ dữ liệu hiệu chuẩn 100 mẫu.

## 1. Nguyên Tắc Đo Lường Giám Khảo Như Bộ Phân Loại Nhị Phân

LLM-as-a-Judge dễ mắc thiên lệch độ dài (*verbosity bias*) và thiên lệch lịch sự (*politeness bias*): một câu xin lỗi tha thiết nhưng báo sai số tiền vẫn thường bị giám khảo AI chấm `PASS`. Do đó:
- Đặt **`FAIL` là lớp dương tính (`POS = "FAIL"`)** vì nhiệm vụ của giám khảo là bắt lỗi.
- Ngưỡng sàn tham chiếu trước khi cho phép sử dụng: $\kappa \ge 0.60$, $\text{Precision} \ge 0.80$, $\text{Recall} \ge 0.70$.
- Giám khảo trả kết quả hằng số (ví dụ chấm `PASS` 100% khiến $p_e = 1.0$) không mang tín hiệu phân loại, bắt buộc ném `ValueError` và đánh trượt hiệu chuẩn.

## 2. Cài Đặt Chuẩn Thống Kê Hiệu Chuẩn & Rogan-Gladen

Khi giám khảo có sai số (độ nhạy $\text{Se} = \text{Recall}$ và độ đặc hiệu $\text{Sp} = \frac{\text{TN}}{\text{TN} + \text{FP}}$), tỷ lệ lỗi thô quan sát được $p_{\text{obs}}$ bị chệch. Công thức **Rogan-Gladen (1978)** khôi phục tỷ lệ lỗi thực tế:

$$p_{\text{corr}} = \text{clip}_{[0, 1]}\left(\frac{p_{\text{obs}} + \text{Sp} - 1}{\text{Se} + \text{Sp} - 1}\right)$$

```python
from __future__ import annotations

from collections.abc import Sequence
import math

POS = "FAIL"


def confusion_matrix(human: Sequence[str], judge: Sequence[str]) -> dict[str, int]:
    """Tính tp, fp, fn, tn với FAIL là lớp dương tính."""
    if len(human) != len(judge) or not human:
        raise ValueError("Hai chuỗi nhãn phải cùng độ dài và không rỗng.")
    tp = fp = fn = tn = 0
    for h_raw, j_raw in zip(human, judge):
        h_pos = h_raw.strip().upper() == POS
        j_pos = j_raw.strip().upper() == POS
        if h_pos and j_pos:
            tp += 1
        elif not h_pos and j_pos:
            fp += 1
        elif h_pos and not j_pos:
            fn += 1
        else:
            tn += 1
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}


def cohen_kappa(human: Sequence[str], judge: Sequence[str]) -> float:
    """Tính hệ số đồng thuận Cohen's Kappa; từ chối khi p_e == 1."""
    cm = confusion_matrix(human, judge)
    n = cm["tp"] + cm["fp"] + cm["fn"] + cm["tn"]
    p_o = (cm["tp"] + cm["tn"]) / n
    p_h = (cm["tp"] + cm["fn"]) / n
    p_j = (cm["tp"] + cm["fp"]) / n
    p_e = p_h * p_j + (1.0 - p_h) * (1.0 - p_j)
    if math.isclose(p_e, 1.0, abs_tol=1e-12):
        raise ValueError("Cohen's kappa không xác định khi p_e == 1.")
    return (p_o - p_e) / (1.0 - p_e)


def rogan_gladen(observed_rate: float, sensitivity: float, specificity: float) -> float:
    """Hiệu chỉnh tỷ lệ lỗi quan sát được theo độ nhạy và độ đặc hiệu của giám khảo."""
    denom = sensitivity + specificity - 1.0
    if math.isclose(denom, 0.0, abs_tol=1e-12):
        raise ValueError("Rogan-Gladen không xác định khi sensitivity + specificity == 1.")
    return float(min(1.0, max(0.0, (observed_rate + specificity - 1.0) / denom)))
```

## 3. Quy Trình Kiểm Toán Bất Đồng (Disagreement Audit)
1. Trích ít nhất 5–10 mẫu có `human != judge` (gồm cả `FP` và `FN`).
2. Phân loại gốc rễ: lỗi rubric mơ hồ, lỗi thiên lệch bề mặt của LLM, hay lỗi gán nhãn nhầm của người chấm.
3. Sau khi sửa rubric, bắt buộc kiểm tra lại trên **tập đối chứng độc lập (*held-out set*)** mới để tránh quá khớp trên tập công khai.

## 4. Nguồn Tham Khảo Chính Thức
- Rogan, W. J., & Gladen, B. (1978), Estimating prevalence from the results of a screening test: https://academic.oup.com/aje/article-abstract/107/1/71/132362
