# Kiến Trúc Phối Hợp Biên – Đám Mây (Edge-to-Cloud Event Filtering & Runtime Tối Ưu)

> Mức kiểm chứng: tài liệu tham khảo kiến trúc hệ thống thị giác biên; đo băng thông và ngưỡng độ tự tin trên tập dữ liệu thực địa trước khi triển khai.

## 1. Bài Toán Nghẽn Băng Thông Khi Đẩy Luồng Video Thô Lên Cloud

Một camera Full HD `1080p @ 25 FPS` chiếm `4–8 Mbps` liên tục; đẩy 20 camera trực tiếp lên máy chủ đám mây làm nổ chi phí mạng và GPU, trong khi 95% thời gian khung hình tĩnh không có sự kiện. Kiến trúc **Hai Tầng (Two-Stage Edge-to-Cloud)** giải quyết triệt để:
- **Tầng Biên (`Edge Node` — Jetson Orin Nano / Raspberry Pi 5 + Hailo-8L / Mini PC OpenVINO):**
  1. Lọc chuyển động siêu nhẹ hoặc chạy model phát hiện nhanh (`YOLOv8n/v11n INT8` trên TensorRT / OpenVINO / ONNX Runtime) ở tốc độ `30 FPS`.
  2. Áp dụng **chống dội sự kiện theo thời gian (`Temporal Debounce` & `Cooldown`)**: đối tượng phải xuất hiện liên tiếp ít nhất $N = 3$ khung hình và cách lần cảnh báo trước trên cùng `track_id` ít nhất $T = 30\,\text{giây}$.
  3. Chỉ cắt vùng ảnh quan tâm (`ROI Crop JPEG` chất lượng 80%, ~`25 KB`) đính kèm siêu dữ liệu JSON và khóa chống gửi trùng `idempotency_key` đẩy về Backend.
- **Tầng Trung Tâm (`Cloud Backend` — FastAPI + VLM / Model Lớn):** Xác minh sâu các ca biên có độ tự tin trung bình (`0.35 <= conf < 0.65`), lưu trữ bằng chứng và đẩy mẫu khó về kho dữ liệu huấn luyện lại (*Active Learning Loop*).

## 2. Mẫu Bộ Lọc Chống Bão Cảnh Báo Ở Thiết Bị Biên (`EdgeEventGate`)

```python
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib


@dataclass
class EdgeEventGate:
    """Chặn nhiễu nhấp nháy từng khung hình và khử lặp cảnh báo theo track_id."""

    min_consecutive_hits: int = 3
    cooldown_sec: float = 30.0
    _streak: dict[int, int] = field(default_factory=dict)
    _last_sent_ts: dict[int, float] = field(default_factory=dict)

    def should_emit(self, camera_id: str, track_id: int, conf: float, now_ts: float, conf_floor: float = 0.50) -> str | None:
        """Trả về idempotency_key nếu đủ điều kiện phát sự kiện lên Cloud, ngược lại trả về None."""
        if conf < conf_floor:
            self._streak[track_id] = 0
            return None
        self._streak[track_id] = self._streak.get(track_id, 0) + 1
        if self._streak[track_id] < self.min_consecutive_hits:
            return None
        last_ts = self._last_sent_ts.get(track_id, -1e9)
        if (now_ts - last_ts) < self.cooldown_sec:
            return None
        self._last_sent_ts[track_id] = now_ts
        bucket = int(now_ts // self.cooldown_sec)
        digest = hashlib.sha256(f"{camera_id}:{track_id}:{bucket}".encode()).hexdigest()[:16]
        return f"evt-{camera_id}-{track_id}-{digest}"
```

## 3. Ma Trận Chọn Runtime Suy Luận Theo Phần Cứng Biên
- **ESP32-S3 / ARM Cortex-M:** `TFLite Micro` + `ESP-NN` / `CMSIS-NN` (mô hình `< 300 KB` INT8).
- **Raspberry Pi 4 / Pi 5 (CPU ARM Cortex-A76):** `NCNN` hoặc `ONNX Runtime ARM64` (FP16 / INT8); gắn thêm `Hailo-8L` khi cần đa luồng camera thời gian thực.
- **Mini PC Intel N100 / Core Ultra:** `OpenVINO Runtime` khai thác iGPU + NPU tích hợp.
- **NVIDIA Jetson Nano / Orin:** `TensorRT Engine` (`FP16` hoặc `INT8` có tập ảnh hiệu chuẩn thực tế).

## 4. Nguồn Tham Khảo Chính Thức
- ONNX Runtime Execution Providers: https://onnxruntime.ai/docs/execution-providers/
- OpenVINO Optimization Guide: https://docs.openvino.ai/2024/openvino-workflow/model-optimization.html
