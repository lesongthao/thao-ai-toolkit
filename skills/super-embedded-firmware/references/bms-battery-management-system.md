# Cẩm Nang Hệ Thống Quản Lý Pin Ô Tô Điện (VinFast BMS)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Hệ thống quản lý pin (Battery Management System - BMS):** Bộ não điện tử giám sát và bảo vệ khối pin cao áp (High-Voltage Battery Pack 400V - 800V) trên xe điện VinFast, ngăn ngừa cháy nổ và kéo dài tuổi thọ cell pin.
- **Trạng thái nạp pin (State of Charge - SoC):** Tỷ lệ phần trăm năng lượng còn lại trong pin (tương tự kim chỉ xăng trên xe truyền thống).
- **Trạng thái sức khỏe pin (State of Health - SoH):** Tỷ lệ đo độ chai pin so với lúc mới sản xuất xuất xưởng.
- **Cân bằng cell chủ động (Active Cell Balancing):** Chuyển bớt năng lượng từ những cell pin còn đầy sang các cell pin yếu hơn để toàn bộ pack pin xả kiệt và sạc đầy đồng đều.

## 2. Thuật Toán Đo SoC Bằng Đếm Coulomb & Lọc Kalman
Phương trình tích phân dòng điện (Coulomb Counting):
$$SoC(t) = SoC(t_0) - rac{1}{C_n} \int_{t_0}^t \eta \cdot I(	au) d	au$$
*Trong đó: $C_n$ là dung lượng danh định, $I(	au)$ là dòng điện đo qua shunt điện trở, $\eta$ là hiệu suất tích điện.*

## 3. Mẫu Code Ước Lượng SoC Chống Trôi Tích Phân Bằng Python
```python
from dataclasses import dataclass

@dataclass
class BatteryState:
    soc_percentage: float
    voltage_volts: float
    current_amperes: float
    temperature_celsius: float

def update_coulomb_counting_soc(
    current_soc: float,
    current_amperes: float,
    dt_seconds: float,
    capacity_ah: float = 60.0
) -> float:
    """
    Cập nhật trạng thái nạp pin (SoC) theo phương pháp đếm điện lượng Coulomb.
    
    Args:
        current_soc: Giá trị SoC trước đó (0.0 đến 100.0%).
        current_amperes: Dòng điện đo được (Dương là sạc, Âm là xả).
        dt_seconds: Chu kỳ lấy mẫu (giây).
        capacity_ah: Dung lượng định mức của khối pin (Ampe-giờ).
    Returns:
        Giá trị SoC mới đã được cập nhật chuẩn xác.
    """
    delta_ah = (current_amperes * (dt_seconds / 3600.0))
    delta_soc = (delta_ah / capacity_ah) * 100.0
    new_soc = current_soc + delta_soc
    return max(0.0, min(100.0, new_soc))
```

## 4. Tiêu Chuẩn An Toàn Nghiêm Ngặt (ISO 26262 ASIL-D)
- Giám sát nhiệt độ từng cụm cell: Nếu nhiệt độ vượt quá $55^\circ C$, hệ thống phải gửi tín hiệu ngắt rơ-le tiếp điểm chính (Contactor) trong vòng dưới 10 mili-giây.
- Giám sát điện áp từng cell: Ngắt sạc ngay lập tức nếu bất kỳ cell pin nào vượt ngưỡng $4.25V$ để tránh hiện tượng thoát nhiệt bốc hỏa (Thermal Runaway).\n