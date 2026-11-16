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
| **Xuất mô hình tối ưu ONNX & TFLite** | `references/edge-ai-model-export-onnx-tflite.md` | Tối ưu hóa đồ thị đồ thị ONNX Runtime, Benchmark đo Latency ms & FPS, Lượng tử hóa INT8 |
| **Huấn luyện mô hình & Fine-tuning** | `references/model-training-and-fine-tuning.md` | Transfer Learning YOLOv8/v11, Early Stopping chống Overfitting, LoRA tiết kiệm VRAM |
| **Đo lường hiệu năng & Metrics** | `references/ml-benchmarking-and-metrics.md` | Đo mAP@50, IoU, Precision, Recall, F1-Score, phân vị độ trễ Latency P50/P95/P99 |
| **Phát hiện bất thường & Đề xuất** | `references/anomaly-detection-and-recommendation.md` | Thuật toán Z-Score / 3-Sigma cho cảm biến thời gian thực, đề xuất ngắt rơ-le an toàn |
| **Lượng tử hóa INT8 & Calibration Data** | `references/int8-ptq-calibration-dataset.md` | Post-Training Quantization (PTQ) với tập hiệu chuẩn 100 ảnh, sai số mAP dưới 1.5% |
| **Tăng tốc GPU bằng NVIDIA TensorRT** | `references/tensorrt-engine-optimization.md` | Xây dựng TensorRT engine, kích hoạt FP16/INT8, tối ưu hóa suy luận camera < 15ms |
| **Nhúng AI vi điều khiển TFLite Micro** | `references/tflite-micro-esp32-deployment.md` | Khởi tạo Tensor Arena tĩnh < 120KB trên ESP32-S3, kích hoạt tập lệnh SIMD ESP-NN |
| **Lập Trình Nhân Tính Toán GPU CUDA C++** | `references/cuda-cpp-kernel-programming.md` | Shared Memory Tiling, Warp Shuffle, Tensor Cores MMA, tối ưu hóa ma trận song song |
| **Huấn Luyện Phân Tán Megatron & DeepSpeed** | `references/distributed-training-megatron-deepspeed.md` | Tensor/Pipeline Parallelism, DeepSpeed ZeRO-3, Bfloat16, FlashAttention-3 |
| **Tối Ưu Nhân OpenAI Triton Python** | `references/triton-kernel-optimization.md` | Lập trình cấp khối Block-level, Memory Coalescing, Fused Softmax Attention |
| **Phẫu Thuật Đồ Thị ONNX & Custom Plugin** | `references/onnx-graph-surgeon-and-custom-ops.md` | ONNX GraphSurgeon, cắt ghép node tùy biến, viết Plugin C++ cho TensorRT |
| **Học Máy Dữ Liệu Bảng XGBoost & Optuna** | `references/classical-machine-learning-xgboost-optuna.md` | Tabular ML với Scikit-learn, XGBoost/LightGBM, Feature Engineering, Bayesian Optuna |
| **Giám Sát Độ Lệch Dữ Liệu Data Drift & MLOps** | `references/data-drift-and-mlops-monitoring.md` | Kiểm định KS-Test phát hiện trôi dạt dữ liệu cảm biến, quản lý vòng đời mô hình MLflow |
| **PyTorch Deep Learning & Tăng Tốc AMP** | `references/pytorch-deep-learning-internals-amp.md` | Custom Dataset/DataLoader pin_memory chống nghẽn I/O, Autocast Mixed Precision tiết kiệm 50% VRAM |
| **Hàm Mất Mát Nâng Cao Focal Loss & LR Schedulers** | `references/advanced-loss-functions-and-schedulers.md` | Focal Loss trị mất cân bằng nhãn Class Imbalance, Cosine Annealing LR Warmup |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Edge AI Invariants)

1. **Hiệu chuẩn dữ liệu đại diện khi lượng tử hóa (Representative Dataset):** Khi nén từ FP32 xuống INT8, bắt buộc phải dùng ít nhất 100-200 mẫu dữ liệu thực tế để tính toán scale và zero-point. Lượng tử hóa mù không có dataset sẽ làm độ chính xác tụt dốc thảm hại.
2. **Khống chế Tensor Arena cho Vi điều khiển:** Với ESP32-S3 hoặc Cortex-M, tổng bộ nhớ dành cho Tensor Arena (chứa trọng số và activations) không được vượt quá 70% dung lượng RAM khả dụng của chip.
