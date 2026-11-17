# Quy Chuẩn Thiết Kế Mạch In (PCB Design Rules) Trên KiCad & Altium Designer

> Mức kiểm chứng: tài liệu tham khảo dựa trên chuẩn IPC-2221 và năng lực gia công phổ thông của các xưởng mạch 2–4 lớp; luôn nạp tệp Design Rules của xưởng gia công cụ thể trước khi chạy DRC.

## 1. Cấu Trúc Xếp Lớp Mạch 4 Lớp Tiêu Chuẩn (`4-Layer Stackup` Dày `1.6 mm`)

Với bo mạch chứa WiFi/BLE (ESP32), giao tiếp camera/USB hoặc ADC độ chính xác cao, cấu trúc xếp lớp **`Signal / GND / Power(Signal) / Signal`** cho hiệu quả chống nhiễu vượt trội so với mạch 2 lớp:
- **L1 (`Top` — Đồng `1 oz / 35 um`):** Linh kiện chính, đường vi sai USB/Ethernet, ăng-ten RF và đường xung nhịp ngắn.
- **L2 (`Inner 1` — `GND Plane` liền khối 100%):** Cách L1 lớp prepreg mỏng (`~0.10 – 0.21 mm`, ví dụ cấu hình `7628` hoặc `2116`), đóng vai trò mặt phẳng tham chiếu trở kháng và lá chắn từ trường.
- **L3 (`Inner 2` — `3V3 / 5V Power`):** Phân vùng nguồn sạch cách xa nhau ít nhất `0.5 mm`.
- **L4 (`Bottom` — Đồng `1 oz / 35 um`):** Đường tín hiệu tốc độ thấp, giắc đấu nối phụ.

## 2. Bảng Thông Số Khai Báo DRC An Toàn (Tương Thích Xưởng Mạch Tiêu Chuẩn Không Phụ Phí)

| Hạng mục DRC | Thông số tối thiểu xưởng hỗ trợ | Thông số khuyến nghị an toàn thực chiến |
| :--- | :--- | :--- |
| **Độ rộng đường tín hiệu / Khoảng cách (`Track / Clearance`)** | `0.127 mm` (`5 mil`) | `0.20 – 0.25 mm` cho tín hiệu số; `>= 0.50 mm` cho nhánh nguồn phụ |
| **Lỗ Via thông thường (`Drill / Pad Diameter`)** | `0.20 mm / 0.40 mm` | **`0.30 mm` lỗ khoan / `0.60 mm` vòng đồng** (bền nhiệt, giá tiêu chuẩn) |
| **Khoảng cách đồng tới mép bo (`Copper to Edge`)** | `0.25 mm` | `>= 0.40 mm` (cho đường phay V-cut chọn `>= 0.50 mm`) |
| **Chữ in lụa (`Silkscreen Width / Height`)** | `0.15 mm / 0.80 mm` | Độ nét `0.15 mm`, cao `1.0 mm`, không đè lên pad hàn hở |

## 3. Công Thức IPC-2221 Tính Bề Rộng Đường Đồng Theo Dòng Tải & Bố Trí Ăng-Ten ESP32

```python
from __future__ import annotations


def ipc2221_external_width_mm(current_a: float, temp_rise_c: float = 10.0, copper_oz: float = 1.0) -> float:
    """Tính bề rộng đường mạch lớp ngoài tối thiểu (mm) theo tiêu chuẩn IPC-2221."""
    if current_a <= 0 or temp_rise_c <= 0 or copper_oz <= 0:
        raise ValueError("Dòng điện, độ tăng nhiệt và độ dày đồng phải dương.")
    area_mils2 = (current_a / (0.048 * (temp_rise_c ** 0.44))) ** (1.0 / 0.725)
    width_mils = area_mils2 / (copper_oz * 1.378)
    return round(width_mils * 0.0254, 3)
```

- **Quy tắc sống còn với mô-đun `ESP32-WROOM-32E` / `ESP32-S3-WROOM`:** Phần ăng-ten PCB của mô-đun phải đặt **nhô hẳn ra sát mép bo mạch** (hoặc khoét vùng `Keep-Out` cấm phủ đồng và cấm đi dây ở **tất cả các lớp L1–L4** rộng ít nhất `15 mm` hai bên ăng-ten). Đặt mảng đồng GND dưới gầm ăng-ten sẽ làm suy giảm $15\text{–}25\,\text{dB}$ sóng WiFi/BLE.

## 4. Nguồn Tham Khảo Chính Thức
- Espressif ESP32 Hardware Design Guidelines (PCB Layout & Antenna Placement): https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html
