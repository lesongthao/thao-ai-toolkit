# Pipeline Xử Lý Webcam USB Thời Gian Thực & YOLOv8

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Phần cứng tương thích:** Webcam máy tính tích hợp hoặc USB Camera rời (Index 0). Tối ưu hóa đọc đa luồng (Multi-threading) triệt tiêu độ trễ đệm (Buffer Lag).

---

## 1. Vấn Đề Lớn Nhất Khi Đọc Webcam Với OpenCV
Nếu chỉ dùng vòng lặp đơn thuần:
```python
cap = cv2.VideoCapture(0)
while True:
    ret, frame = cap.read()
    results = model(frame) # Suy luận mất 50ms - 100ms
```
Bộ đệm phần cứng (Hardware Buffer) của webcam sẽ bị ứ đọng khung hình cũ. Chỉ sau vài giây, video hiển thị sẽ bị trễ (lag) so với thực tế từ 1 đến 3 giây!

---

## 2. Giải Pháp: Bộ Đọc Đa Luồng (Threaded Camera Grabber)

Tách riêng việc "lấy khung hình mới nhất" sang một luồng (Thread) chạy ngầm liên tục:

```python
"""Bộ đọc camera đa luồng triệt tiêu độ trễ đệm."""

import threading
import time
from typing import Optional, Tuple
import cv2
import numpy as np


class ThreadedWebcam:
    """Đọc khung hình liên tục trên thread nền để đảm bảo luôn lấy frame mới nhất."""

    def __init__(self, src: int = 0) -> None:
        self.stream = cv2.VideoCapture(src)
        # Thiết lập độ phân giải chuẩn 720p hoặc 480p cho tốc độ cao
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        self.grabbed, self.frame = self.stream.read()
        self.stopped = False
        self.lock = threading.Lock()

        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self) -> None:
        while not self.stopped:
            grabbed, frame = self.stream.read()
            if grabbed:
                with self.lock:
                    self.grabbed = grabbed
                    self.frame = frame
            time.sleep(0.005)  # Tránh chiếm 100% CPU thread

    def read(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Trả về khung hình mới nhất."""
        with self.lock:
            if not self.grabbed:
                return False, None
            return True, self.frame.copy()

    def stop(self) -> None:
        """Dừng camera và giải phóng tài nguyên."""
        self.stopped = True
        if self.thread.is_alive():
            self.thread.join(timeout=1.0)
        self.stream.release()
```

---

## 3. Tích Hợp Mô Hình Nhận Diện YOLOv8n

Sử dụng phiên bản Nano (`yolov8n.pt`) để đạt tốc độ thời gian thực trên CPU máy tính cá nhân (>25 FPS):

```python
"""Chạy nhận diện vật thể với YOLOv8 và đo FPS thực tế."""

import cv2
import time
from ultralytics import YOLO


def run_detection_pipeline() -> None:
    cam = ThreadedWebcam(src=0)
    model = YOLO("yolov8n.pt")  # Tải mô hình nhẹ nhất

    prev_time = time.time()

    try:
        while True:
            ret, frame = cam.read()
            if not ret or frame is None:
                continue

            # Suy luận với ngưỡng tự tin 0.5 (Conf > 50%)
            results = model(frame, conf=0.5, verbose=False)
            annotated_frame = results[0].plot()

            # Tính toán và hiển thị chỉ số FPS thực tế
            curr_time = time.time()
            fps = 1.0 / (curr_time - prev_time + 1e-6)
            prev_time = curr_time

            cv2.putText(
                annotated_frame,
                f"FPS: {fps:.1f}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Webcam YOLOv8 Realtime - Thao AI Toolkit", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cam.stop()
        cv2.destroyAllWindows()
```
