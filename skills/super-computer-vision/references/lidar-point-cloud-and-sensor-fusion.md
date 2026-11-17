# Cẩm Nang Đám Mây Điểm LiDAR 3D & Dung Hợp Cảm Biến (Sensor Fusion)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Đám mây điểm LiDAR 3D (3D Point Cloud):** Là tập hợp hàng triệu điểm tọa độ không gian $(x, y, z)$ cùng cường độ phản xạ được bắn ra bởi cảm biến quét laser.
- **Dung hợp cảm biến (Sensor Fusion):** Kết hợp ưu điểm của Camera (giàu thông tin màu sắc, phân loại vật thể tốt) với LiDAR (đo khoảng cách và kích thước 3D cực kỳ chuẩn xác, không bị ảnh hưởng bởi bóng đêm hay ánh sáng chói).
- **Bộ lọc Kalman mở rộng (Extended Kalman Filter - EKF):** Thuật toán ước lượng trạng thái tối ưu, kết hợp các phép đo rung lắc từ cảm biến quán tính IMU với tọa độ LiDAR để tính toán vị trí xe chính xác đến từng centimet.

## 2. Quy Trình Tiền Xử Lý Đám Mây Điểm LiDAR
1. **Lọc thông dải không gian (PassThrough Filter):** Cắt bỏ các điểm nằm ngoài phạm vi quan tâm (ROI) của xe bãi đỗ.
2. **Giảm mẫu theo ô thể tích (Voxel Grid Downsampling):** Chia không gian thành các khối hộp kích thước cố định (ví dụ $5cm \times 5cm \times 5cm$) và lấy trọng tâm, giúp giảm 90% số lượng điểm mà không làm mất hình dáng vật thể.
3. **Phân đoạn mặt đường phẳng (RANSAC Plane Segmentation):** Tách riêng các điểm thuộc mặt đường nhựa để tập trung nhận diện chướng ngại vật nổi.

## 3. Mẫu Code Lọc Voxel Grid Bằng Open3D
```python
import numpy as np
import open3d as o3d

def preprocess_point_cloud(raw_points: np.ndarray, voxel_size: float = 0.05) -> np.ndarray:
    """
    Tiền xử lý và nén giảm mẫu đám mây điểm LiDAR 3D.
    
    Args:
        raw_points: Mảng numpy chứa các điểm tọa độ (N, 3).
        voxel_size: Kích thước cạnh của ô thể tích voxel (mét).
    Returns:
        Mảng numpy các điểm đã lọc sạch và giảm mẫu tối ưu.
    """
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(raw_points)
    
    # Thực hiện lọc giảm mẫu bằng Voxel Grid
    downsampled_pcd = pcd.voxel_down_sample(voxel_size=voxel_size)
    
    # Loại bỏ nhiễu ngoại vi (Statistical Outlier Removal)
    cleaned_pcd, _ = downsampled_pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
    
    return np.asarray(cleaned_pcd.points)
```

## 4. Tiêu Chuẩn Thực Chiến Cho Xe Tự Hành
- Ma trận biến đổi giữa Camera và LiDAR (Extrinsic Calibration) phải được cân chỉnh định kỳ bằng bàn cờ chuẩn Checkerboard.
- Thời gian trễ giữa tín hiệu Camera và LiDAR không được vượt quá 10 mili-giây để tránh lệch khung hình khi xe di chuyển tốc độ cao.
