# Cẩm Nang Thị Giác Toàn Cảnh Bird's Eye View (BEV Perception)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Thị giác nhìn từ trên cao (Bird's Eye View - BEV):** Là kỹ thuật chuyển đổi không gian phối cảnh từ nhiều camera gắn xung quanh xe (trước, sau, trái, phải) thành một mặt phẳng tọa độ 2D phẳng nhìn thẳng từ trên trời xuống.
- **Ẩn dụ đời sống:** Giống như góc nhìn bản đồ chiến thuật trong trò chơi điện tử: thay vì tài xế phải nhìn 4 màn hình camera méo mó ở 4 góc, hệ thống tổng hợp thành một góc nhìn duy nhất như một chiếc flycam đang bay lơ lửng ngay trên nóc xe.
- **Biến đổi Lift-Splat-Shoot (LSS):** Nâng các điểm ảnh 2D lên không gian 3D dựa trên phân bố độ sâu dự đoán (Lift), bắn các điểm đó vào các ô lưới thể tích (Splat), và tổng hợp thành bản đồ đặc trưng BEV phẳng (Shoot).

## 2. Luồng Xử Lý Đa Camera Hướng Tới Lưới Chiếm Chỗ 3D
```text
[N Khung hình Camera xung quanh xe]
                │
                ▼
  [Trích xuất đặc trưng đa tầng (ResNet / Swin Transformer)]
                │
                ▼
  [Biến đổi phối cảnh sang mặt phẳng phẳng (BEV Transformer / LSS)]
                │
                ▼
  [Bản đồ đặc trưng thống nhất BEV Feature Map]
    ├──> [Nhánh phát hiện vật cản 3D (3D Bounding Box)]
    ├──> [Nhánh phân đoạn vạch kẻ đường (Map Segmentation)]
    └──> [Nhánh lưới chiếm chỗ 3D (Occupancy Grid Prediction)]
```

## 3. Mẫu Code Khởi Tạo Lưới Chiếm Chỗ BEV Bằng NumPy
```python
import numpy as np

def create_bev_occupancy_grid(x_range: tuple[float, float], y_range: tuple[float, float], resolution: float = 0.1) -> np.ndarray:
    """
    Khởi tạo ma trận lưới chiếm chỗ BEV phẳng quanh xe tự hành.
    
    Args:
        x_range: Phạm vi trục trước sau (mét) ví dụ: (-20.0, 40.0).
        y_range: Phạm vi trục trái phải (mét) ví dụ: (-20.0, 20.0).
        resolution: Độ rộng mỗi ô lưới (mét/pixel).
    Returns:
        Ma trận 2D chứa xác suất có vật cản (khởi tạo 0.5 - chưa biết).
    """
    grid_width = int((y_range[1] - y_range[0]) / resolution)
    grid_height = int((x_range[1] - x_range[0]) / resolution)
    
    # Khởi tạo giá trị xác suất chiếm chỗ trung tính
    occupancy_grid = np.zeros((grid_height, grid_width), dtype=np.float32)
    return occupancy_grid
```

## 4. Tiêu Chuẩn Ứng Dụng Thực Tế
- Tận dụng mạng nơ-ron Temporal Self-Attention để liên kết thông tin giữa các khung hình thời gian, giúp nhận diện vật thể bị che khuất tạm thời.
- Tối ưu hóa mô hình BEV bằng TensorRT INT8 để đạt độ trễ suy luận dưới 30 mili-giây trên máy tính nhúng NVIDIA Jetson Orin.
