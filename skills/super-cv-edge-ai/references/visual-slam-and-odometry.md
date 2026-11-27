# Cẩm Nang Visual SLAM & Đo Đạc Quang Học (Visual Odometry)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Định vị và lập bản đồ đồng thời (Visual SLAM - Simultaneous Localization and Mapping):** Kỹ thuật cho phép robot hoặc xe tự hành sử dụng camera để vừa vẽ bản đồ môi trường xung quanh vừa tự xác định tọa độ của chính nó trong bản đồ đó.
- **Đo đạc quang học (Visual Odometry - VO):** Ước tính quãng đường và góc quay của xe giữa hai khung hình liên tiếp bằng cách theo dõi sự dịch chuyển của các điểm ảnh.
- **Ẩn dụ đời sống:** Giống như một người đi vào một khu rừng lạ trong sương mù: anh ta nhìn các gốc cây hoặc tảng đá đặc biệt (điểm mốc Feature Points) để nhớ đường đi, và khi quay lại gặp đúng tảng đá cũ thì anh ta nhận ra mình đã đi giáp một vòng tròn (Đóng vòng lặp - Loop Closure).

## 2. Kiến Trúc Ba Luồng Xử Lý Của ORB-SLAM3
```text
[Khung hình Camera] ──> [Luồng theo dõi (Tracking Thread)]
                                │ (Ước lượng vị trí tốc độ cao 30 FPS)
                                ▼
                       [Luồng vẽ bản đồ cục bộ (Local Mapping Thread)]
                                │ (Thêm Keyframe & Tối ưu hóa Bundle Adjustment)
                                ▼
                       [Luồng đóng vòng lặp (Loop Closing & Merging)]
                                  (Triệt tiêu sai số trôi dạt Drift Error)
```

## 3. Mẫu Code Trích Xuất Điểm Đặc Trưng ORB Bằng OpenCV
```python
import cv2
import numpy as np

def extract_orb_keypoints(frame_gray: np.ndarray, max_features: int = 1000) -> tuple[list[cv2.KeyPoint], np.ndarray]:
    """
    Trích xuất các điểm đặc trưng ORB nhanh chóng cho Visual Odometry.
    
    Args:
        frame_gray: Khung ảnh xám đầu vào từ camera.
        max_features: Số lượng điểm đặc trưng tối đa cần lấy.
    Returns:
        Bộ tuple gồm danh sách điểm đặc trưng và ma trận mô tả descriptor.
    """
    orb_detector = cv2.ORB_create(
        nfeatures=max_features,
        scaleFactor=1.2,
        nlevels=8,
        edgeThreshold=31
    )
    keypoints, descriptors = orb_detector.detectAndCompute(frame_gray, None)
    return keypoints, descriptors
```

## 4. Tiêu Chuẩn Ổn Định Trong Môi Trường Thiếu Sáng
- Kết hợp dữ liệu quán tính IMU (Visual-Inertial SLAM - VINS) khi đi qua hầm tối hoặc bề mặt tường trắng không có vân kết cấu.
- Kiểm tra ma trận hiệp phương sai sai số để kích hoạt chế độ tái định vị (Relocalization) khi xe bị mất dấu.
