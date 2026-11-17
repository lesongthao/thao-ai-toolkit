"""Ví dụ webcam lấy khung hình mới; chưa tích hợp YOLO hoặc đo độ trễ."""
from __future__ import annotations

import threading
from typing import Any

import cv2


class VideoGrabber:
    def __init__(self, source: int | str = 0) -> None:
        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            self.cap.release()
            raise RuntimeError("Không mở được camera")
        self.stopped = threading.Event()
        self.lock = threading.Lock()
        self.frame: Any | None = None
        self.thread = threading.Thread(target=self._capture, daemon=True)

    def start(self) -> None:
        self.thread.start()

    def _capture(self) -> None:
        try:
            while not self.stopped.is_set():
                ok, frame = self.cap.read()
                if not ok:
                    self.stopped.set()
                    break
                with self.lock:
                    self.frame = frame
        finally:
            self.cap.release()

    def read(self) -> Any | None:
        with self.lock:
            return None if self.frame is None else self.frame.copy()

    def stop(self) -> None:
        self.stopped.set()
        self.thread.join(timeout=2)
        # Một số backend có read() chặn lâu; không cam kết dừng ngay.
        if self.thread.is_alive():
            raise RuntimeError("Backend camera chưa dừng; cần cấu hình timeout riêng")


def main() -> None:
    grabber = VideoGrabber(0)
    grabber.start()
    try:
        while not grabber.stopped.is_set():
            frame = grabber.read()
            if frame is not None:
                cv2.imshow("Webcam example", frame)
            if cv2.waitKey(10) & 0xFF == ord("q"):
                break
    finally:
        grabber.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
