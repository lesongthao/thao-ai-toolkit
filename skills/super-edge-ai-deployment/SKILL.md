---
name: super-edge-ai-deployment
description: "Huấn luyện, tối ưu hóa và triển khai mô hình ML/Deep Learning lên phần cứng biên (Edge AI): PyTorch AMP, XGBoost/Optuna, lượng tử hóa INT8 PTQ, ONNX Runtime, OpenVINO, TensorRT (Jetson), TFLite Micro (ESP32-S3), CUDA/Triton và lọc sự kiện Edge-to-Cloud."
---
# super-edge-ai-deployment

- Xác nhận phần cứng đích (VRAM/SRAM, tập lệnh tăng tốc), mục tiêu độ trễ và độ sụt giảm chính xác cho phép trước khi nén mô hình.
- Lượng tử hóa INT8 bắt buộc đi kèm tập dữ liệu hiệu chuẩn đại diện và phép đo so sánh trước/sau nén.
- Với luồng camera biên nhiều kênh, lọc sự kiện và chống dội tại biên trước khi đẩy ảnh cắt lên đám mây.

## Tham khảo theo nhu cầu

- [Cẩm Nang Hàm Mất Mát Nâng Cao & Lịch Điều Chỉnh Tốc Độ Học](references/advanced-loss-functions-and-schedulers.md)
- [Phát Hiện Bất Thường Cảm Biến (Anomaly Detection) & Đề Xuất Hành Động](references/anomaly-detection-and-recommendation.md)
- [Cẩm Nang Học Máy Dữ Liệu Bảng & Tối Ưu Siêu Tham Số (XGBoost & Optuna)](references/classical-machine-learning-xgboost-optuna.md)
- [Cẩm Nang Lập Trình Nhân Tính Toán GPU CUDA C/C++](references/cuda-cpp-kernel-programming.md)
- [Cẩm Nang Giám Sát Độ Lệch Dữ Liệu & MLOps (Data Drift & MLflow)](references/data-drift-and-mlops-monitoring.md)
- [Cẩm Nang Huấn Luyện Phân Tán Mô Hình Lớn (Megatron & DeepSpeed)](references/distributed-training-megatron-deepspeed.md)
- [Quy Trình Xuất Mô Hình Edge AI Tối Ưu (PyTorch -> ONNX & TFLite)](references/edge-ai-model-export-onnx-tflite.md)
- [Kiến Trúc Phối Hợp Biên – Đám Mây (Edge-to-Cloud Event Filtering & Runtime Tối Ưu)](references/edge-to-cloud-event-filtering-pipeline.md)
- [Lượng Tử Hóa INT8 Sau Huấn Luyện (PTQ) & Tập Hiệu Chuẩn (Calibration Dataset)](references/int8-ptq-calibration-dataset.md)
- [Đo Lường Hiệu Năng Mô Hình Học Máy (ML Benchmarking & Evaluation Metrics)](references/ml-benchmarking-and-metrics.md)
- [Quy Trình Huấn Luyện Mô Hình (Training) & Tinh Chỉnh (Fine-Tuning) Chuẩn Mực](references/model-training-and-fine-tuning.md)
- [Cẩm Nang Phẫu Thuật Đồ Thị ONNX & Custom Plugin TensorRT](references/onnx-graph-surgeon-and-custom-ops.md)
- [Cẩm Nang PyTorch Chuyên Sâu & Huấn Luyện Tăng Tốc AMP](references/pytorch-deep-learning-internals-amp.md)
- [Tăng Tốc Suy Luận AI Bằng NVIDIA TensorRT (Engine Optimization)](references/tensorrt-engine-optimization.md)
- [Triển Khai Mô Hình AI Lên Vi Điều Khiển ESP32 (TensorFlow Lite Micro)](references/tflite-micro-esp32-deployment.md)
- [Cẩm Nang Tối Ưu Nhân Tính Toán OpenAI Triton](references/triton-kernel-optimization.md)
