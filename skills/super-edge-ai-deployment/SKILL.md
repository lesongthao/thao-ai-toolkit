---
name: super-edge-ai-deployment
description: Kỹ thuật nén, tối ưu hóa và triển khai mô hình Deep Learning trên phần cứng biên (Edge AI): Raspberry Pi, NVIDIA Jetson, ESP32-S3 AI, Kendryte K210. Lượng tử hóa INT8, xuất ONNX, tăng tốc TensorRT và TFLite Micro.
---

# 🔬 Super Skill: Edge AI & Model Optimization (v2.0)

> **Mục tiêu:** Đưa các mô hình AI phức tạp vào hoạt động mượt mà trên phần cứng giới hạn (CPU yếu, RAM chỉ từ vài trăm KB đến vài GB), đạt tốc độ thời gian thực (> 30 FPS).

---

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Nền tảng Triển khai | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **Lượng tử hóa mô hình (Quantization)**| `references/model-quantization-int8.md` | Post-Training Quantization (PTQ), hiệu chuẩn phân phối (Calibration Dataset), ép cân INT8 |
| **Chuẩn hóa đồ thị bằng ONNX** | `references/onnx-runtime-optimization.md` | Export PyTorch -> ONNX, cắt gọt đồ thị (Graph Pruning), Execution Providers (OpenVINO/DirectML) |
| **Tăng tốc NVIDIA Jetson** | `references/tensorrt-jetson-acceleration.md` | Xây dựng TensorRT `.engine`, bật FP16/INT8, tận dụng nhân Tensor Cores tăng tốc gấp 5 lần |
| **Nhúng AI vào ESP32-S3 & K210** | `references/tflite-micro-esp32.md` | Tính toán kích thước Tensor Arena, ánh xạ thư viện ESP-NN tối ưu tập lệnh SIMD |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Edge AI Invariants)

1. **Hiệu chuẩn dữ liệu đại diện khi lượng tử hóa (Representative Dataset):** Khi nén từ FP32 xuống INT8, bắt buộc phải dùng ít nhất 100-200 mẫu dữ liệu thực tế để tính toán scale và zero-point. Lượng tử hóa mù không có dataset sẽ làm độ chính xác tụt dốc thảm hại.
2. **Khống chế Tensor Arena cho Vi điều khiển:** Với ESP32-S3 hoặc Cortex-M, tổng bộ nhớ dành cho Tensor Arena (chứa trọng số và activations) không được vượt quá 70% dung lượng RAM khả dụng của chip.
