# Cẩm Nang Giám Sát Độ Lệch Dữ Liệu & MLOps (Data Drift & MLflow)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Độ lệch dữ liệu và khái niệm (Data Drift & Concept Drift):** Sau khi mô hình AI được đưa vào vận hành thực tế, phân phối dữ liệu đầu vào trong đời thực dần dần thay đổi so với dữ liệu huấn luyện trong phòng thí nghiệm (ví dụ: cảm biến bị lão hóa theo năm tháng, thời tiết thay đổi theo mùa), khiến mô hình suy giảm độ chính xác nghiêm trọng.
- **Ẩn dụ đời sống:** Giống như một chiếc la bàn: khi bạn đi vào khu vực có mỏ quặng kim loại lớn, từ trường môi trường thay đổi khiến kim la bàn bị lệch hướng; hệ thống MLOps đóng vai trò như chuông cảnh báo nhắc nhở kỹ sư cần hiệu chuẩn lại la bàn.
- **Kiểm định Kolmogorov-Smirnov (KS-Test):** Phép toán thống kê định lượng đo khoảng cách lớn nhất giữa hai hàm phân bố tích lũy để khẳng định dữ liệu có bị trôi dạt có ý nghĩa thống kê hay không ($p	ext{-value} < 0.05$).

## 2. Mã Nguồn Phát Hiện Độ Lệch Phân Phối Dữ Liệu Cảm Biến
```python
from scipy import stats
import numpy as np

def detect_sensor_data_drift(baseline_data: np.ndarray, current_data: np.ndarray, threshold: float = 0.05) -> dict[str, any]:
    """
    Phát hiện sự trôi dạt phân phối dữ liệu cảm biến đo xa bằng kiểm định KS-Test.

    Args:
        baseline_data: Dữ liệu chuẩn lúc mô hình được nghiệm thu ban đầu.
        current_data: Dữ liệu thực tế thu thập trong 7 ngày gần nhất.
        threshold: Ngưỡng ý nghĩa thống kê (mặc định 0.05).
    Returns:
        Từ điển chứa giá trị thống kê KS, p-value và kết luận trôi dạt.
    """
    ks_stat, p_value = stats.ks_2samp(baseline_data, current_data)
    is_drifted = bool(p_value < threshold)

    return {
        "ks_statistic": float(ks_stat),
        "p_value": float(p_value),
        "drift_detected": is_drifted,
        "action_required": "Cần tái huấn luyện (Retrain) mô hình" if is_drifted else "Mô hình ổn định"
    }
```

## 3. Tiêu Chuẩn Đăng Ký Mô Hình MLflow (Model Registry)
- Lưu vết đầy đủ các tham số (Hyperparameters), siêu dữ liệu (Metadata) và đồ thị ROC-AUC tương ứng với từng phiên bản mô hình (`mlflow.log_params()`).
- Thiết lập quy trình chuyển đổi trạng thái mô hình rõ ràng: `Staging` (Kiểm thử thực địa) $
ightarrow$ `Production` (Vận hành chính thức) $
ightarrow$ `Archived` (Lưu trữ lịch sử).\n
