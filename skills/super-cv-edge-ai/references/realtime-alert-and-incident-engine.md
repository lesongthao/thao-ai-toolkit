# Động Cơ Cảnh Báo Thời Gian Thực & Hàng Rào Ảo (Realtime Alert & Virtual Tripwire)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Giám sát khu vực an ninh bãi xe, trạm sạc VinFast hoặc dây chuyền sản xuất; tự động kích hoạt cảnh báo khi có vật thể xâm nhập vùng cấm *(ROI - Region of Interest)* hoặc đi ngược chiều.

---

## 1. Bản Chất Hàng Rào Ảo (Virtual Tripwire) & Vùng Quan Sát (ROI)

- **Vùng quan sát *(ROI - Region of Interest)*:** Thay vì phân tích toàn bộ khung hình camera rộng lớn, ta chỉ khoanh vùng một đa giác cụ thể (ví dụ: khu vực trạm biến áp, cửa ra vào bãi xe).
- **Hàng rào ảo *(Tripwire)*:** Giống như một sợi dây vô hình kẻ ngang đường. Khi tọa độ trọng tâm *(Centroid)* của xe hoặc người cắt ngang qua đường kẻ theo hướng bị cấm $\rightarrow$ Kích hoạt báo động tức thì!

---

## 2. Mã Mẫu: Phát Hiện Xâm Nhập Vùng Cấm Bằng Đa Giác OpenCV

```python
"""Module kiểm tra tọa độ đối tượng có xâm nhập vùng cấm hay không."""

from typing import List, Tuple
import cv2
import numpy as np


class IntrusionAlertEngine:
    """Động cơ phát hiện xâm nhập và kích hoạt cảnh báo an ninh."""

    def __init__(self, zone_points: List[Tuple[int, int]]) -> None:
        """Khởi tạo vùng đa giác cấm.

        Args:
            zone_points: Danh sách các đỉnh (x, y) của đa giác vùng cấm.
        """
        self.zone_polygon = np.array(zone_points, np.int32).reshape((-1, 1, 2))

    def is_inside_zone(self, box: Tuple[int, int, int, int]) -> bool:
        """Kiểm tra tâm điểm của vật thể có nằm trong vùng cấm không.

        Args:
            box: Tọa độ hộp bao (x1, y1, x2, y2).

        Returns:
            bool: True nếu xâm nhập, False nếu an toàn.
        """
        x1, y1, x2, y2 = box
        # Lấy điểm đáy giữa của vật thể (vị trí chân người hoặc bánh xe chạm đất)
        bottom_center = (int((x1 + x2) / 2), int(y2))

        # Sử dụng hàm cv2.pointPolygonTest: kết quả >= 0 nghĩa là nằm trên hoặc trong đa giác
        distance = cv2.pointPolygonTest(self.zone_polygon, bottom_center, False)
        return distance >= 0

    def draw_zone(self, frame: np.ndarray, is_alert: bool = False) -> np.ndarray:
        """Vẽ vùng cấm lên khung hình camera với màu sắc trực quan."""
        color = (0, 0, 255) if is_alert else (255, 150, 0)  # Đỏ khi báo động, Vàng khi bình thường
        cv2.polylines(frame, [self.zone_polygon], True, color, 2)
        return frame
```

---

## 3. Cơ Chế Phát Cảnh Báo Đa Kênh (Alert Dispatcher)
1. **Giao diện Web/Dashboard:** Bắn sự kiện qua **WebSocket** với mã màu đỏ `bg-rose-50 border-rose-300` để nhấp nháy trên màn hình trực ca.
2. **Thiết bị phần cứng (ESP32/Arduino):** Gửi bản tin MQTT kích hoạt relay đóng còi hú hoặc đèn chớp tại trạm bảo vệ.
3. **Kênh di động:** Gửi ảnh chụp bằng chứng vi phạm kèm dấu thời gian *(Timestamp)* qua **Telegram Bot API** hoặc Webhook thông báo về thiết bị của người vận hành.
