"""
Mẫu Pipeline Xử Lý Video Đa Luồng (OpenCV + Object Detection)
Tác giả: Lê Sông Thao
Mục tiêu: Đọc luồng Camera RTSP không bị trễ (Zero-Latency Frame Grabber)
"""

import queue
import threading
import time
import cv2
from typing import Optional, Tuple


class RTSPVideoGrabber(threading.Thread):
    """Luồng độc lập chuyên đọc khung hình từ Camera, chống nghẽn buffer."""

    def __init__(self, rtsp_url: str):
        super().__init__(daemon=True)
        self.rtsp_url = rtsp_url
        self.cap = cv2.VideoCapture(self.rtsp_url)
        self.q: queue.Queue = queue.Queue(maxsize=2)
        self.running = True

    def run(self) -> None:
        while self.running and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.01)
                continue
            # Nếu queue đầy, bỏ khung hình cũ để luôn giữ khung hình mới nhất
            if self.q.full():
                try:
                    self.q.get_nowait()
                except queue.Empty:
                    pass
            self.q.put(frame)

    def read(self) -> Optional[any]:
        """Lấy khung hình mới nhất."""
        try:
            return self.q.get(timeout=0.1)
        except queue.Empty:
            return None

    def stop(self) -> None:
        self.running = False
        if self.cap.isOpened():
            self.cap.release()


def main():
    print("Khởi động Camera Pipeline...")
    # Thay 0 bằng link RTSP thực tế: rtsp://user:pass@192.168.1.100:554/stream1
    grabber = RTSPVideoGrabber(0)
    grabber.start()

    try:
        while True:
            frame = grabber.read()
            if frame is None:
                continue

            # Bước tiền xử lý: Resize khung hình về chuẩn 640x640 cho Deep Learning
            input_tensor = cv2.resize(frame, (640, 640))

            # TODO: Đưa input_tensor vào mô hình YOLO / ONNX Runtime
            # detections = model.predict(input_tensor)

            cv2.imshow("Realtime Vision Pipeline", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        grabber.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
