# Hiệu Chuẩn Camera & Biến Đổi Phối Cảnh Đo Khoảng Cách Thực Tế (Perspective Homography)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Ánh xạ tọa độ điểm ảnh pixel 2D trên màn hình camera sang khoảng cách thực tế mét (m) trên mặt đường bãi xe hoặc làn đường xe VinFast bằng ma trận biến đổi phối cảnh *(Perspective Transformation)*.

---

## 1. Bản Chất Của Biến Đổi Phối Cảnh (Theo Feynman)

- **Hiện tượng mắt nhìn:** Nhìn đường ray xe lửa, ta thấy hai thanh ray càng ra xa càng chụm lại thành hình thang, dù ngoài đời chúng song song tuyệt đối!
- **Giải pháp Feynman:** Biến đổi phối cảnh *(Bird's-Eye View)* giống như một chiếc **máy bay không người lái bay thẳng lên trên đỉnh đầu chụp vuông góc xuống mặt đất**:
  - Nó "kéo căng" hình thang phối cảnh trở lại thành hình chữ nhật chuẩn xác.
  - Từ đó, ta có thể đo chính xác: *"Khoảng cách giữa đuôi xe trước và đầu xe sau là 1.8 mét!"*.

---

## 2. Mã Mẫu: Tính Ma Trận Phối Cảnh Và Đo Khoảng Cách Thực Tế Bằng OpenCV

```python
"""Module ánh xạ tọa độ pixel sang mét thực tế bằng ma trận Homography."""

from typing import List, Tuple
import cv2
import numpy as np


class DistanceEstimatorBirdEye:
    """Đo khoảng cách vật lý giữa hai xe dựa trên ma trận phối cảnh 4 điểm."""

    def __init__(
        self,
        src_points: List[Tuple[float, float]],
        dst_points: List[Tuple[float, float]],
    ) -> None:
        """Khởi tạo ma trận biến đổi từ 4 góc mặt đường sang tọa độ phẳng (Mét).

        Args:
            src_points: 4 điểm pixel trên ảnh camera gốc [(x1,y1), (x2,y2), ...].
            dst_points: 4 điểm thực tế tương ứng tính bằng mét [(X1,Y1), ...].
        """
        src = np.array(src_points, dtype=np.float32)
        dst = np.array(dst_points, dtype=np.float32)
        # Tính ma trận phối cảnh 3x3
        self.matrix, _ = cv2.findHomography(src, dst)

    def calculate_real_distance(
        self,
        point1_pixel: Tuple[float, float],
        point2_pixel: Tuple[float, float],
    ) -> float:
        """Đo khoảng cách Euclid thực tế (Mét) giữa 2 điểm pixel trên mặt đường.

        Args:
            point1_pixel: Điểm bánh xe 1 (x, y).
            point2_pixel: Điểm bánh xe 2 (x, y).

        Returns:
            float: Khoảng cách thực tế tính bằng mét (m).
        """
        p1 = np.array([[[point1_pixel[0], point1_pixel[1]]]], dtype=np.float32)
        p2 = np.array([[[point2_pixel[0], point2_pixel[1]]]], dtype=np.float32)

        # Chuyển đổi sang tọa độ thực phẳng
        p1_real = cv2.perspectiveTransform(p1, self.matrix)[0][0]
        p2_real = cv2.perspectiveTransform(p2, self.matrix)[0][0]

        distance = float(np.sqrt((p1_real[0] - p2_real[0]) ** 2 + (p1_real[1] - p2_real[1]) ** 2))
        return round(distance, 2)
```

---

## 3. Ứng Dụng Thực Tế Trên Bãi Xe Thông Minh
- Tự động đo khoảng cách giữa xe đang tiến vào và thanh chắn barrier: Nếu khoảng cách $< 1.5\text{m}$ mà barrier chưa mở $\rightarrow$ Tự động ngắt relay phanh an toàn!
