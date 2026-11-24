# Kiểm Định Thống Kê: Paired Bootstrap CI, Ước Lượng pass@k / pass^k & Slice Gate

> Mức kiểm chứng: đã kiểm chứng với `scipy>=1.15` và `numpy>=2.2` trên Python 3.12.

## 1. Khoảng Tin Cậy Ghép Cặp (Paired Bootstrap Confidence Interval)

So sánh hai phiên bản tác tử trên **cùng tập câu hỏi theo cùng thứ tự**: đơn vị lấy mẫu lặp là **điểm trung bình qua các hạt giống trên từng câu hỏi (`per-item mean`)**. Một sự sụt giảm được coi là có ý nghĩa thống kê khi cận trên của khoảng tin cậy 95% hiệu $(\text{PR} - \text{Baseline})$ nằm hoàn toàn dưới $0$ ($\text{CI}_{\text{high}} < 0$).

```python
from __future__ import annotations

from collections.abc import Sequence
import math

import numpy as np
from scipy import stats as sp_stats


def paired_bootstrap_ci(
    pr_scores: Sequence[float],
    base_scores: Sequence[float],
    *,
    n_resamples: int = 1000,
    rng_seed: int = 2027,
    confidence: float = 0.95,
) -> tuple[float, float, float]:
    """Trả về (mean_diff, ci_low, ci_high) cho hiệu ghép cặp PR - Baseline."""
    if len(pr_scores) != len(base_scores) or not pr_scores:
        raise ValueError("Hai dãy điểm theo item phải cùng độ dài và không rỗng.")
    arr_a = np.asarray(pr_scores, dtype=float)
    arr_b = np.asarray(base_scores, dtype=float)
    if np.array_equal(arr_a, arr_b):
        return (0.0, 0.0, 0.0)

    def _diff(x: np.ndarray, y: np.ndarray, axis: int = -1) -> np.ndarray:
        return np.mean(x, axis=axis) - np.mean(y, axis=axis)

    res = sp_stats.bootstrap(
        (arr_a, arr_b),
        _diff,
        n_resamples=n_resamples,
        paired=True,
        method="percentile",
        confidence_level=confidence,
        rng=np.random.default_rng(rng_seed),
    )
    return (float(np.mean(arr_a - arr_b)), float(res.confidence_interval.low), float(res.confidence_interval.high))
```

## 2. Phân Biệt `pass@k` (Khám Phá) Và `pass^k` (Độ Tin Cậy Sản Xuất)

- **`pass@k` (Chen et al., 2021):** Xác suất **ít nhất 1** trong $k$ lần chạy đạt ($1 - \binom{n-c}{k} / \binom{n}{k}$). Phù hợp khi có bộ kiểm tra lọc nghiệm (như sinh code có compiler).
- **`pass^k` ($\tau$-bench, Yao et al., 2024):** Xác suất **cả $k$ lần chạy đều đạt** ($\binom{c}{k} / \binom{n}{k}$). Phù hợp cho Agent giao dịch khách hàng, nơi 1 lần lỗi trong 5 lần chạy đã gây thiệt hại thật. Luôn có $\text{pass}^k \le \text{pass}@1 \le \text{pass}@k$.

```python
def _check_nck(n: int, c: int, k: int) -> None:
    for val in (n, c, k):
        if isinstance(val, bool) or not isinstance(val, int):
            raise ValueError("n, c, k phải là kiểu int (không nhận bool).")
    if n < 1 or c < 0 or c > n or k < 1 or k > n:
        raise ValueError(f"Tham số không hợp lệ: n={n}, c={c}, k={k}.")


def pass_at_k(n: int, c: int, k: int) -> float:
    """Ước lượng không chệch xác suất ít nhất 1 trong k lần thử đạt."""
    _check_nck(n, c, k)
    return 1.0 - (math.comb(n - c, k) / math.comb(n, k))


def pass_hat_k(n: int, c: int, k: int) -> float:
    """Ước lượng không chệch xác suất toàn bộ k lần thử đều đạt."""
    _check_nck(n, c, k)
    return math.comb(c, k) / math.comb(n, k)
```

## 3. Kiểm Tra Nhiễu A/A & Cổng Lát Cắt (Slice Gate)
- **Dải nhiễu A/A:** Chạy cùng một tác tử trên hai bộ hạt giống độc lập để đo độ dao động tự nhiên $\Delta_{AA}$. Ngưỡng sàn chặn PR phải nằm **ngoài** dải nhiễu A/A để không chặn nhầm PR trung thực.
- **Giới hạn cỡ mẫu:** Với $k = 5$ hạt giống, lỗi xác suất $1/3$ vẫn có $(2/3)^5 \approx 13.2\%$ khả năng lọt qua cả 5 lần chạy trên một câu; muốn bắt lỗi hiếm cần tăng số lượng hạt giống trên luồng kiểm tra đêm thay vì hạ ngưỡng sàn.
- **Slice Gate:** Điểm trung bình toàn tập dễ che khuất hồi quy nghiêm trọng trên nhóm nhỏ (ví dụ nhóm có chi tiền `money_movement` hoặc chuyển cấp `escalation`). Luôn gắn thẻ lát cắt từ **nhãn chuẩn** (không gắn từ đầu ra của tác tử) và áp ngưỡng riêng cho từng lát cắt trọng yếu.

## 4. Nguồn Tham Khảo Chính Thức
- SciPy Bootstrap API: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html
- $\tau$-bench (Yao et al., 2024): https://arxiv.org/abs/2406.12045
