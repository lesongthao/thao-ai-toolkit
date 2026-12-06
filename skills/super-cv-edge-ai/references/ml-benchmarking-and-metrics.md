# Đo Lường Hiệu Năng Mô Hình Học Máy (ML Benchmarking & Evaluation Metrics)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Định lượng độ chính xác toán học (mAP, IoU, Precision, Recall, F1-Score) và hiệu năng phần cứng thực tế (Độ trễ Latency P95/P99, Tốc độ khung hình FPS, Bộ nhớ RAM/VRAM tiêu thụ).

---

## 1. Bản Chất Các Thước Đo Khoa Học Trong Học Máy (Theo Feynman)

- **`IoU (Intersection over Union)` *(Tỷ lệ phần giao trên phần hợp)*:**
  - Đo độ lệch giữa hộp bao AI vẽ ra và hộp bao nhãn thật do con người khoanh. Nếu hộp của AI trùng khít trên 50% diện tích $\rightarrow$ Tính là đoán trúng vị trí!
- **`Precision` *(Độ chuẩn xác)*:**
  - Trong 100 chiếc xe mà AI hô to *"Tôi thấy xe hơi!"*, có bao nhiêu chiếc thực sự là xe hơi thật? (Tránh báo động giả).
- **`Recall` *(Độ bao phủ / Độ nhạy)*:**
  - Trong bãi đỗ xe thực tế có 100 chiếc xe đang đỗ, AI phát hiện được bao nhiêu chiếc? (Tránh bỏ sót xe).
- **`mAP@50 (Mean Average Precision tại ngưỡng IoU 0.5)`:**
  - Điểm tổng kết toàn diện của mô hình phát hiện vật thể (tương tự điểm tổng hợp đa tiêu chí khi nghiệm thu hệ thống thị giác).

---

## 2. Mã Mẫu Đo Lường Độ Trễ (Latency Percentiles P50/P95/P99) & FPS

Khi triển khai lên xe hơi VinFast, độ trễ trung bình không quan trọng bằng **độ trễ tệ nhất *(P99 - 99th Percentile Latency)***, vì một cú trễ 500ms khi phanh xe có thể gây nguy hiểm:

```python
"""Module đo đạc chỉ số độ trễ P50, P95, P99 và tốc độ khung hình FPS thực tế."""

import time
from typing import Dict, List
import numpy as np


def benchmark_inference_latency(
    latencies_ms: List[float],
) -> Dict[str, float]:
    """Tính toán các chỉ số phân vị độ trễ chuẩn kỹ thuật công nghiệp.

    Args:
        latencies_ms: Danh sách thời gian thực thi của từng lần suy luận (Miligiây).

    Returns:
        Dict[str, float]: Bảng chỉ số thống kê P50, P95, P99, Trung bình và FPS.
    """
    if not latencies_ms:
        return {}

    sorted_latencies = sorted(latencies_ms)
    n = len(sorted_latencies)

    p50 = sorted_latencies[int(n * 0.50)]
    p95 = sorted_latencies[int(n * 0.95)]
    p99 = sorted_latencies[int(n * 0.99)]
    avg_latency = float(np.mean(sorted_latencies))
    fps = 1000.0 / avg_latency if avg_latency > 0 else 0.0

    return {
        "avg_ms": round(avg_latency, 2),
        "p50_ms": round(p50, 2),
        "p95_ms": round(p95, 2),
        "p99_ms": round(p99, 2),
        "fps": round(fps, 1),
    }
```

---

## 3. Tiêu Chuẩn Nghiệm Thu Cấp Sản Xuất (Production Gate)
| Tiêu chí | Ngưỡng đạt chuẩn (Pass) | Ý nghĩa kỹ thuật |
| :--- | :---: | :--- |
| **mAP@50 (Biển số xe)** | $\ge 95\%$ | Đảm bảo không đọc nhầm biển số của khách hàng |
| **P99 Latency** | $\le 45\text{ms}$ | Không bao giờ bị khựng hình quá 1/20 giây |
| **CPU Usage** | $\le 60\%$ | Giữ lại 40% CPU cho hệ điều hành và các tác vụ khác |
| **RAM Footprint** | $\le 500\text{MB}$ | Chạy mượt mà trên các máy tính mini hoặc bo mạch biên |
