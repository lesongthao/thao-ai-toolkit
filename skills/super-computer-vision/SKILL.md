---
name: super-computer-vision
description: Kỹ thuật xây dựng pipeline thị giác máy tính và phân tích camera thời gian thực (OpenCV, YOLOv8/v11, RTSP Streaming). Nhận diện vật thể, theo dõi đối tượng (Tracking), kiểm định ngoại quan khuyết tật sản phẩm.
---

# 👁️ Super Skill: Computer Vision & Video Analytics (v2.0)

> **Mục tiêu:** Xử lý luồng camera công nghiệp và video độ nét cao với độ trễ tối thiểu (< 50ms), không giật lag khung hình (Zero Frame Drop), tích hợp mô hình Deep Learning chuẩn xác.

---

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Tác vụ Thị Giác | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **Xử lý Webcam USB & YOLOv8 thời gian thực** | `references/webcam-yolo-pipeline.md` | Bộ đọc đa luồng (Threaded Grabber) chống trễ đệm buffer, YOLOv8n CPU > 25 FPS |
| **Phát hiện & Theo dõi xe liên tục** | `references/object-detection-and-tracking.md` | ByteTrack liên kết bounding box, chống nhảy ID xe khi bị che khuất |
| **Nhận diện biển số xe LPR & OCR** | `references/license-plate-and-ocr-pipeline.md` | Tiền xử lý CLAHE thích ứng ánh sáng, chuẩn hóa biển số Việt Nam từ đồ án 9.6 điểm |
| **Động cơ cảnh báo thời gian thực & ROI** | `references/realtime-alert-and-incident-engine.md` | Hàng rào ảo Virtual Tripwire, phát hiện xâm nhập vùng cấm, bắn cảnh báo đa kênh |
| **Hiệu chuẩn Camera & Đo khoảng cách mét** | `references/camera-calibration-perspective.md` | Ma trận phối cảnh Homography góc nhìn chim bay (Bird's Eye), đo khoảng cách xe theo mét |
| **Kiểm tra khuyết tật ngoại quan Visual QA** | `references/defect-inspection-visual-qa.md` | Phát hiện vết trầy xước bề mặt sơn vỏ xe, trừ ảnh và lọc hình thái học Morphology |
| **Đọc luồng Camera RTSP độ trễ siêu thấp** | `references/rtsp-zero-latency-streaming.md` | Ép bộ đệm BUFFERSIZE = 1, xả sạch khung hình trễ, tự kết nối lại khi mất sóng |
| **Đám Mây Điểm LiDAR 3D & Dung Hợp Cảm Biến** | `references/lidar-point-cloud-and-sensor-fusion.md` | Lọc VoxelGrid, PointNet++, dung hợp Camera + LiDAR bằng Extended Kalman Filter (EKF) |
| **Visual SLAM & Đo Đạc Quang Học** | `references/visual-slam-and-odometry.md` | ORB-SLAM3, trích xuất điểm đặc trưng, Bundle Adjustment và đóng vòng lặp Loop Closure |
| **Tái Tạo 3D NeRF & 3D Gaussian Splatting** | `references/nerf-and-3d-gaussian-splatting.md` | Trường bức xạ nơ-ron NeRF, 3DGS rasterization thời gian thực 100+ FPS không gian bãi đỗ |
| **Thị Giác Toàn Cảnh Bird's Eye View (BEV)** | `references/bev-perception-autonomous-driving.md` | BEVFormer, Lift-Splat-Shoot, lưới chiếm chỗ 3D Occupancy Grid cho xe tự hành VinFast |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Vision Invariants)

1. **Tuyệt đối không chạy hàm suy luận AI trực tiếp trên luồng đọc Video:** Hàm `cv2.VideoCapture.read()` phải chạy trên một Thread riêng biệt chỉ làm nhiệm vụ lấy khung hình mới nhất. Nếu chạy AI trên cùng luồng, buffer camera sẽ bị đầy và gây độ trễ (latency lag) tích lũy lên tới hàng chục giây!
2. **Kích thước khung hình đầu vào (Input Resolution Scaling):** Luôn resize ảnh về đúng kích thước chuẩn của mô hình (ví dụ $640 \times 640$) bằng phép nội suy nhanh (`cv2.INTER_LINEAR`) trước khi đưa vào mạng nơ-ron, không đưa ảnh gốc 4K vào suy luận.
