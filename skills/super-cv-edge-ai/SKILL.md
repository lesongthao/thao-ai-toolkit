---
name: super-cv-edge-ai
description: "Thị giác máy tính & triển khai Edge AI thực chiến: OpenCV, YOLOv8/v11, ByteTrack, RTSP độ trễ thấp, Homography, LPR, Visual QA, LiDAR/SLAM/BEV/3DGS, huấn luyện PyTorch AMP, XGBoost/Optuna, lượng tử hóa INT8 PTQ, ONNX, TensorRT và TFLite Micro (ESP32-S3)."
---

# Thị Giác Máy Tính & Triển Khai Edge AI (`super-cv-edge-ai`)

1. Xác nhận nguồn ảnh/camera thực, thiết bị đích (`CPU/GPU/Jetson/ESP32-S3`), mục tiêu độ trễ và độ sụt giảm chính xác cho phép trước khi chọn mô hình; không báo FPS khi chưa đo thực tế.
2. Tiền xử lý đúng tỷ lệ (*Letterbox*) và xử lý mất kết nối/dừng luồng an toàn; lọc sự kiện chống dội tại biên trước khi đẩy lên đám mây.
3. Lượng tử hóa *INT8 PTQ (Lượng tử hóa sau huấn luyện 8-bit)* luôn phải dùng tập hiệu chuẩn đại diện và đo đối chiếu trước/sau nén.

## Tham khảo theo nhu cầu

- **Thị giác máy tính & Camera:** [Webcam USB & YOLOv8](references/webcam-yolo-pipeline.md), [Zero-Latency RTSP](references/rtsp-zero-latency-streaming.md), [Object Detection & ByteTrack](references/object-detection-and-tracking.md), [Perspective Homography](references/camera-calibration-perspective.md), [Biển Số Xe VN (LPR)](references/license-plate-and-ocr-pipeline.md), [Defect Visual QA](references/defect-inspection-visual-qa.md), [Realtime Alert Tripwire](references/realtime-alert-and-incident-engine.md), [BEV Perception](references/bev-perception-autonomous-driving.md), [LiDAR Sensor Fusion](references/lidar-point-cloud-and-sensor-fusion.md), [Visual SLAM](references/visual-slam-and-odometry.md), [NeRF & 3DGS](references/nerf-and-3d-gaussian-splatting.md).
- **Huấn luyện & Tối ưu Edge:** [Model Training & Fine-Tuning](references/model-training-and-fine-tuning.md), [PyTorch Internals & AMP](references/pytorch-deep-learning-internals-amp.md), [Loss & Schedulers](references/advanced-loss-functions-and-schedulers.md), [XGBoost & Optuna](references/classical-machine-learning-xgboost-optuna.md), [Export ONNX & TFLite](references/edge-ai-model-export-onnx-tflite.md), [INT8 PTQ Calibration](references/int8-ptq-calibration-dataset.md), [TensorRT Optimization](references/tensorrt-engine-optimization.md), [ONNX Graph Surgeon](references/onnx-graph-surgeon-and-custom-ops.md), [TFLite Micro ESP32](references/tflite-micro-esp32-deployment.md), [Edge-to-Cloud Filtering](references/edge-to-cloud-event-filtering-pipeline.md), [CUDA C/C++](references/cuda-cpp-kernel-programming.md), [OpenAI Triton](references/triton-kernel-optimization.md), [Distributed Megatron/DeepSpeed](references/distributed-training-megatron-deepspeed.md), [ML Benchmarking](references/ml-benchmarking-and-metrics.md), [Anomaly Detection](references/anomaly-detection-and-recommendation.md), [Data Drift & MLflow](references/data-drift-and-mlops-monitoring.md).
