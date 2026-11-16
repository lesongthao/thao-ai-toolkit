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
| **Đọc luồng RTSP không bị delay** | `references/opencv-realtime-optimization.md` | Tách luồng đọc khung hình (Frame Grabber Thread), giải mã phần cứng VAAPI/CUDA |
| **Nhận diện vật thể bằng YOLO** | `references/yolo-detection-pipeline.md` | Batching, Non-Maximum Suppression (NMS), lọc theo ngưỡng tự tin (Confidence > 0.6) |
| **Kiểm tra khuyết tật & Ngoại quan xe** | `references/defect-inspection-algorithms.md` | Thuật toán trừ nền, phát hiện vết trầy xước bề mặt, khoanh vùng bất thường |
| **Theo dõi đối tượng (Object Tracking)** | `references/object-tracking-sort-bytetrack.md` | Thuật toán ByteTrack / BoT-SORT, đếm xe ra vào cổng, chống nhảy ID khi bị che khuất |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Vision Invariants)

1. **Tuyệt đối không chạy hàm suy luận AI trực tiếp trên luồng đọc Video:** Hàm `cv2.VideoCapture.read()` phải chạy trên một Thread riêng biệt chỉ làm nhiệm vụ lấy khung hình mới nhất. Nếu chạy AI trên cùng luồng, buffer camera sẽ bị đầy và gây độ trễ (latency lag) tích lũy lên tới hàng chục giây!
2. **Kích thước khung hình đầu vào (Input Resolution Scaling):** Luôn resize ảnh về đúng kích thước chuẩn của mô hình (ví dụ $640 \times 640$) bằng phép nội suy nhanh (`cv2.INTER_LINEAR`) trước khi đưa vào mạng nơ-ron, không đưa ảnh gốc 4K vào suy luận.
