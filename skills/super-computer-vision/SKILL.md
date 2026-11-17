---
name: super-computer-vision
description: "Thị giác máy tính & phân tích camera theo dữ liệu thực: OpenCV, YOLOv8/v11, ByteTrack, luồng RTSP độ trễ thấp, hiệu chuẩn Homography, biển số LPR, kiểm định ngoại quan, LiDAR, Visual SLAM, BEV và 3DGS."
---
# super-computer-vision

- Xác nhận nguồn, backend, phần cứng và yêu cầu độ trễ.
- Chọn đồng bộ/đa luồng theo phép đo; xử lý mất camera và dừng tiến trình.
- Tiền xử lý đúng mô hình, giữ tỷ lệ/letterbox nếu cần; không luôn ép ảnh vuông.
- Không tuyên bố FPS hoặc zero latency khi chưa đo.

## Tham khảo theo nhu cầu

- [Cẩm Nang Thị Giác Toàn Cảnh Bird's Eye View (BEV Perception)](references/bev-perception-autonomous-driving.md)
- [Hiệu Chuẩn Camera & Biến Đổi Phối Cảnh Đo Khoảng Cách Thực Tế (Perspective Homography)](references/camera-calibration-perspective.md)
- [Kiểm Tra Khuyết Tật Bề Mặt & Ngoại Quan Sản Phẩm (Defect Inspection Visual QA)](references/defect-inspection-visual-qa.md)
- [Pipeline Nhận Diện Biển Số Xe Việt Nam (LPR) & Xử Lý Ảnh Chuyên Sâu](references/license-plate-and-ocr-pipeline.md)
- [Cẩm Nang Đám Mây Điểm LiDAR 3D & Dung Hợp Cảm Biến (Sensor Fusion)](references/lidar-point-cloud-and-sensor-fusion.md)
- [Cẩm Nang Tái Tạo 3D Thời Gian Thực (NeRF & 3D Gaussian Splatting)](references/nerf-and-3d-gaussian-splatting.md)
- [Phát Hiện & Theo Dõi Đối Tượng Thời Gian Thực (Object Detection & ByteTrack)](references/object-detection-and-tracking.md)
- [Động Cơ Cảnh Báo Thời Gian Thực & Hàng Rào Ảo (Realtime Alert & Virtual Tripwire)](references/realtime-alert-and-incident-engine.md)
- [Đọc Luồng Camera IP RTSP Độ Trễ Siêu Thấp (Zero-Latency RTSP)](references/rtsp-zero-latency-streaming.md)
- [Cẩm Nang Visual SLAM & Đo Đạc Quang Học (Visual Odometry)](references/visual-slam-and-odometry.md)
- [Pipeline Xử Lý Webcam USB Thời Gian Thực & YOLOv8](references/webcam-yolo-pipeline.md)
