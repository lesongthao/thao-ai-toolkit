# Cẩm Nang Tái Tạo 3D Thời Gian Thực (NeRF & 3D Gaussian Splatting)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Trường bức xạ nơ-ron (Neural Radiance Fields - NeRF):** Dùng mạng nơ-ron sâu để học hàm ánh xạ từ tọa độ không gian 3D $(x, y, z)$ và góc nhìn $(\theta, \phi)$ sang màu sắc và mật độ thể tích.
- **3D Gaussian Splatting (3DGS):** Bước đột phá vượt bậc năm 2023, thay thế mạng nơ-ron chậm chạp bằng hàng triệu khối hình elip 3D mềm (3D Gaussians). Mỗi khối elip mang thông tin vị trí, độ giãn nở, độ trong suốt và hàm điều hòa cầu (Spherical Harmonics) cho màu sắc thay đổi theo góc nhìn.
- **Ẩn dụ đời sống:** Thay vì dùng cọ vẽ tỉ mỉ từng hạt bụi trong không gian (rất chậm), ta thả hàng triệu giọt mực 3D trong suốt vào không khí và chiếu ánh sáng qua; kết quả hiển thị cực kỳ mượt mà ở tốc độ trên 100 khung hình/giây.

## 2. So Sánh Hiệu Năng Kỹ Thuật Giữa NeRF Và 3DGS
| Tiêu chí so sánh | NeRF Cổ Điển | 3D Gaussian Splatting (3DGS) |
| :--- | :--- | :--- |
| **Tốc độ hiển thị (Render FPS)** | Rất chậm (1 - 5 FPS trên GPU khủng) | Siêu nhanh (> 100 FPS thời gian thực) |
| **Thời gian huấn luyện** | Hàng giờ đến hàng ngày | 15 - 30 phút trên GPU đơn lẻ |
| **Bản chất biểu diễn** | Trọng số mạng nơ-ron ngầm (Implicit) | Các hạt hình học tường minh (Explicit) |
| **Yêu cầu phần cứng** | GPU chuyên dụng đắt tiền | Chạy mượt mà trên cả trình duyệt Web |

## 3. Cấu Trúc Hạt 3D Gaussian Trong Python
```python
from dataclasses import dataclass
import numpy as np

@dataclass
class Gaussian3DParticle:
    """Đặc tả tham số của một khối elip 3D Gaussian Splatting."""
    position_xyz: np.ndarray        # Tọa độ tâm (3,)
    scale_factors: np.ndarray       # Bán kính trục chính (3,)
    rotation_quaternion: np.ndarray # Tứ nguyên xoay hướng (4,)
    opacity_alpha: float            # Độ đục mờ từ 0.0 đến 1.0
    spherical_harmonics: np.ndarray # Hệ số màu phụ thuộc góc nhìn (16, 3)
```

## 4. Ứng Dụng Thực Chiến Trong Xe Bãi Đỗ VinFast
- Tái tạo không gian bãi đỗ xe 3D đa tầng siêu nét từ video quay bằng điện thoại.
- Giả lập camera ảo từ mọi góc độ để sinh dữ liệu kiểm thử (Synthetic Data) cho bài toán nhận diện biển số xe và điểm đỗ trống.
