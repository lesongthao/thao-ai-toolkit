# Quy Trình Xuất Mô Hình Edge AI Tối Ưu (PyTorch -> ONNX & TFLite)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Chuyển đổi mô hình Deep Learning thành định dạng siêu nhẹ (ONNX / TFLite INT8) để chạy mượt mà trên máy tính cá nhân và thiết bị nhúng với độ trễ thấp nhất.

---

## 1. Tại Sao Phải Chuyển Đổi Sang ONNX?
Mô hình PyTorch gốc (`.pt` / `.pth`) phụ thuộc vào thư viện PyTorch đồ sộ (>1GB RAM). Khi chuyển sang **ONNX (Open Neural Network Exchange)**:
- Không cần cài đặt PyTorch, chỉ cần thư viện `onnxruntime` siêu nhẹ (<30MB).
- Tự động tối ưu hóa các phép toán (Constant Folding, Fusion các lớp Conv + BatchNorm).
- Chạy nhanh hơn từ 2x đến 5x trên CPU.

---

## 2. Mã Mẫu Xuất Mô Hình YOLO Sang ONNX Bằng Python

```python
"""Xuất mô hình YOLOv8 sang ONNX và đo tốc độ suy luận."""

from pathlib import Path
import time
import numpy as np
import onnxruntime as ort
from ultralytics import YOLO


def export_and_benchmark(model_path: str = "yolov8n.pt") -> None:
    # 1. Tải và xuất mô hình sang ONNX
    model = YOLO(model_path)
    onnx_file = model.export(format="onnx", dynamic=False, imgsz=640)
    print(f"Đã xuất mô hình ONNX thành công: {onnx_file}")

    # 2. Khởi tạo ONNX Runtime Session tối ưu CPU
    session_options = ort.SessionOptions()
    session_options.graph_optimization_level = (
        ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    )
    session_options.intra_op_num_threads = 4  # Số luồng CPU

    session = ort.InferenceSession(str(onnx_file), session_options)
    input_name = session.get_inputs()[0].name

    # 3. Tạo dữ liệu giả lập (Dummy Input) kích thước 1x3x640x640
    dummy_input = np.random.randn(1, 3, 640, 640).astype(np.float32)

    # Khởi động (Warm-up)
    for _ in range(5):
        _ = session.run(None, {input_name: dummy_input})

    # Benchmark đo độ trễ trung bình qua 50 lần chạy
    latencies = []
    for _ in range(50):
        start = time.perf_counter()
        _ = session.run(None, {input_name: dummy_input})
        latencies.append((time.perf_counter() - start) * 1000)

    avg_latency = sum(latencies) / len(latencies)
    print(f"-> Độ trễ suy luận trung bình (Latency): {avg_latency:.2f} ms")
    print(f"-> Tốc độ xử lý ước tính: {1000.0 / avg_latency:.1f} FPS")


if __name__ == "__main__":
    export_and_benchmark()
```

---

## 3. Lượng Tử Hóa INT8 (Post-Training Quantization)
- **Kích thước mô hình:** Giảm 4 lần (ví dụ: từ 16MB xuống ~4MB).
- **Yêu cầu an toàn:** Cần tập dữ liệu đại diện (Calibration Dataset) từ 100-200 ảnh thực tế để đảm bảo sai số độ chính xác (mAP degradation) $< 1.5\%$.
