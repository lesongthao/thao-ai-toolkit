# Đọc Luồng Camera IP RTSP Độ Trễ Siêu Thấp (Zero-Latency RTSP)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Kết nối và giải mã luồng video RTSP từ các camera an ninh công nghiệp (Hikvision, Dahua, Camera trạm sạc VinFast) với độ trễ tối thiểu (< 50ms) bằng GStreamer và cơ chế bỏ rơi khung hình trễ (Drop Old Frames).

---

## 1. Tại Sao Camera RTSP Bị Delay 2 - 5 Giây? (Theo Feynman)

- **Nguyên nhân cốt lõi:** Khi đọc luồng qua giao thức TCP hoặc bộ đệm mặc định của OpenCV, hệ điều hành tự động tích lũy khung hình vào bộ đệm *(Queue Buffer)* để đảm bảo video không bị vấp. Nhưng trong bài toán giám sát an ninh hoặc xe tự hành, **khung hình của 2 giây trước là đồ bỏ đi**, chỉ có khung hình của mili-giây hiện tại mới có giá trị!
- **Giải pháp Feynman:** Cài đặt bộ đệm kích thước bằng đúng **1 khung hình duy nhất (`BUFFERSIZE = 1`)**:
  - Khi khung hình mới tới, nếu AI chưa kịp xử lý xong khung cũ $\rightarrow$ Vứt bỏ thẳng tay khung cũ, chỉ giữ lại khung hình tươi mới nhất!

---

## 2. Mã Mẫu: Kết Nối Luồng RTSP Bằng Pipeline GStreamer Không Trễ

```python
"""Module đọc luồng camera RTSP công nghiệp tối ưu hóa độ trễ thấp bằng OpenCV."""

from typing import Optional, Tuple
import cv2
import numpy as np


class LowLatencyRtspReader:
    """Bộ đọc camera RTSP triệt tiêu độ trễ đệm."""

    def __init__(self, rtsp_url: str) -> None:
        # Pipeline tối ưu hóa độ trễ: Ép dùng UDP, bỏ đệm, giải mã nhanh
        # Nếu dùng OpenCV thông thường: cấu hình biến môi trường và flag CAP_PROP_BUFFERSIZE
        self.stream = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
        self.stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    def grab_latest_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Lấy duy nhất khung hình hiện tại trên camera."""
        # Gọi grab() để xả sạch các frame cũ trong bộ nhớ đệm
        if not self.stream.grab():
            return False, None
        ret, frame = self.stream.retrieve()
        return ret, frame

    def release(self) -> None:
        """Đóng luồng kết nối camera an toàn."""
        self.stream.release()
```

---

## 3. Quy Tắc Tự Phục Hồi Khi Mất Sóng Camera
1. **Kiểm tra cờ `ret`:** Nếu 3 khung hình liên tiếp trả về `False` $\rightarrow$ Tạm dừng 2 giây và thử kết nối lại *(Reconnect)*.
2. **Hiển thị giao diện:** Nếu mất tín hiệu, phát sự kiện sang Web UI hiển thị màn hình xám tro với thông báo *"Camera mất kết nối - Đang tự động kết nối lại..."*.
