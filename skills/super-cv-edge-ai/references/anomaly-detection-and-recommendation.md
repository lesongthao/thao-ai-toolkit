# Phát Hiện Bất Thường Cảm Biến (Anomaly Detection) & Đề Xuất Hành Động

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Phát hiện sớm các dấu hiệu hỏng hóc của động cơ xe, trạm pin, hoặc cảm biến IoT bằng thuật toán học máy không giám sát (Isolation Forest / Statistical Z-Score) và tự động đưa ra đề xuất xử lý tối ưu.

---

## 1. Bản Chất Của Anomaly Detection Trong Công Nghiệp (Theo Feynman)

- **Tại sao không dùng phân loại thông thường?** Trong nhà máy hoặc xe hơi đang chạy tốt, 99.99% dữ liệu thu thập được là dữ liệu bình thường. Dữ liệu khi xe bị cháy pin hay gãy trục quay gần như không có để huấn luyện.
- **Giải pháp Feynman:** Giống như một **chú chó bảo vệ quen mặt các thành viên trong gia đình**. Chú chó không cần biết kẻ trộm trông như thế nào, nó chỉ cần biết: *"Kẻ này có mùi và hành vi hoàn toàn khác lạ so với những người quen thuộc hàng ngày!"* $\rightarrow$ Lập tức sủa báo động!

---

## 2. Mã Mẫu: Phát Hiện Xung Gai Dữ Liệu Bất Thường Bằng Thuật Toán Z-Score

```python
"""Module phát hiện số đo cảm biến dị biệt bằng độ lệch chuẩn Z-Score và đề xuất hành động."""

from typing import Dict, List, Tuple
import numpy as np


class SensorAnomalyDetector:
    """Phát hiện giá trị bất thường trên dòng dữ liệu chuỗi thời gian (Time-series)."""

    def __init__(self, z_threshold: float = 3.0) -> None:
        """Khởi tạo với ngưỡng độ lệch chuẩn (Mặc định 3-Sigma: 99.7% độ tin cậy)."""
        self.z_threshold = z_threshold

    def detect_and_recommend(
        self,
        historical_values: List[float],
        current_value: float,
    ) -> Dict[str, Any]:
        """Đánh giá giá trị cảm biến hiện tại và đưa ra đề xuất kỹ thuật.

        Args:
            historical_values: Chuỗi số đo ổn định trước đó.
            current_value: Giá trị đo mới nhất vừa gửi về.

        Returns:
            Dict[str, Any]: Báo cáo phân tích và hành động đề xuất.
        """
        if len(historical_values) < 10:
            return {"is_anomaly": False, "reason": "Chưa đủ dữ liệu lịch sử để hiệu chuẩn."}

        mean = float(np.mean(historical_values))
        std = float(np.std(historical_values)) + 1e-6

        z_score = abs(current_value - mean) / std

        if z_score > self.z_threshold:
            return {
                "is_anomaly": True,
                "current_val": current_value,
                "expected_mean": round(mean, 2),
                "z_score": round(z_score, 2),
                "severity": "CRITICAL" if z_score > 5.0 else "WARNING",
                "recommended_action": "Phát hiện giá trị nhảy vọt đột ngột. Cần kích hoạt quạt giải nhiệt hoặc ngắt rơ-le nguồn để bảo vệ thiết bị.",
            }

        return {
            "is_anomaly": False,
            "current_val": current_value,
            "z_score": round(z_score, 2),
            "recommended_action": "Hệ thống hoạt động ổn định trong dải quy chuẩn.",
        }
```

---

## 3. Quy Trình Đề Xuất Hành Động Thông Minh (Action Recommendation)
1. **Mức Nhẹ (Warning):** Ghi nhật ký vào cơ sở dữ liệu SQLite, tăng tần suất đọc cảm biến từ 5 giây lên 1 giây để theo dõi sát sao.
2. **Mức Khẩn Cấp (Critical):** Gửi tín hiệu ngắt phần cứng *(Hardware Interrupt)* qua chân GPIO của ESP32 để đóng ngắt rơ-le phụ tải trong thời gian $< 10ms$.
