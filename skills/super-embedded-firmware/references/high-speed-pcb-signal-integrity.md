# Cẩm Nang Toàn Vẹn Tín Hiệu & Mạch In Cao Tần (Signal Integrity)

> Mức kiểm chứng: tài liệu tham khảo kỹ thuật mạch cao tần, chưa nghiệm thu trên môi trường đích. Kiểm tra hằng số điện môi của nhà xưởng trước khi chốt bề rộng đường mạch.

## 1. Bản Chất Cốt Lõi & Chiều Dài Tới Hạn Đường Truyền
- **Toàn vẹn tín hiệu (*Signal Integrity — SI*):** Giữ sườn xung số không bị vọt lố (*overshoot*), rung chuông (*ringing*) hay phản xạ sóng khi đi từ chân phát tới chân thu.
- **Tiêu chí coi một dây mạch là đường truyền cao tần:** Không phụ thuộc tần số lặp lại xung nhịp mà phụ thuộc **thời gian sườn lên $t_r$ (*Rise Time*)**. Trên vật liệu FR4 (vận tốc lan truyền $v \approx 15\,\text{cm/ns}$), khi chiều dài dây $L > \frac{t_r \cdot v}{6}$ (ví dụ $t_r = 1\,\text{ns} \Rightarrow L_{\text{crit}} \approx 2.5\,\text{cm}$), dây mạch bắt buộc phải phối hợp trở kháng.

## 2. Quy Chuẩn Đi Dây Vi Sai (USB 2.0/3.0, CAN FD/XL, Ethernet, MIPI CSI Camera)

| Chuẩn giao tiếp | Trở kháng vi sai $Z_{\text{diff}}$ | Lệch chiều dài tối đa ($\Delta L$) | Quy tắc đi dây bắt buộc |
| :--- | :--- | :--- | :--- |
| **USB 2.0 High-Speed** | $90\,\Omega \pm 10\%$ | $\le 1.25\,\text{mm}$ | Không đặt stub rẽ nhánh; đặt TVS điện dung thấp $< 1\,\text{pF}$ sát giắc |
| **USB 3.x / PCIe** | $85\text{–}90\,\Omega$ / $85\text{–}100\,\Omega$ | $\le 0.12\,\text{mm}$ ($5\,\text{mils}$) | Tụ nối tầng AC coupling $100\,\text{nF}$ gói `0402`, khoét đồng dưới pad nếu cần |
| **100BASE-T1 / Gigabit Ethernet** | $100\,\Omega \pm 10\%$ | $\le 0.50\,\text{mm}$ | Cách ly đường vi sai khỏi nguồn xung ít nhất $5\times$ bề rộng đường mạch |
| **CAN FD / CAN XL** | $120\,\Omega$ | $\le 2.50\,\text{mm}$ | Trở đầu cuối tách đôi (*Split Termination*) $2 \times 60\,\Omega$ kèm tụ $4.7\,\text{nF}$ xuống GND |

## 3. Công Thức Xấp Xỉ Trở Kháng Microstrip & Hàm Tính Kiểm Tra Nhanh

$$Z_0 \approx \frac{87}{\sqrt{\varepsilon_r + 1.41}} \ln \left( \frac{5.98 h}{0.8 w + t} \right)$$

```python
from __future__ import annotations

import math


def microstrip_z0_ohm(width_mm: float, dielectric_h_mm: float, trace_t_mm: float = 0.035, er: float = 4.4) -> float:
    """Ước lượng trở kháng đặc tính đơn cực Z0 (Ohm) của đường Microstrip trên nền FR4."""
    if width_mm <= 0 or dielectric_h_mm <= 0 or trace_t_mm <= 0:
        raise ValueError("Kích thước hình học đường mạch phải lớn hơn 0.")
    ratio = (5.98 * dielectric_h_mm) / (0.8 * width_mm + trace_t_mm)
    return round((87.0 / math.sqrt(er + 1.41)) * math.log(ratio), 2)
```

## 4. Quy Tắc Thực Chiến Khi Chuyển Lớp Qua Lỗ Via
- Mỗi khi đường tín hiệu cao tần đổi từ lớp 1 sang lớp 4 qua lỗ via, dòng hồi tiếp trên mặt phẳng GND cũng phải chuyển mặt tham chiếu: bắt buộc đặt **2 lỗ `Return GND Vias` cách lỗ tín hiệu $< 1.5\,\text{mm}$**.
- Áp dụng quy tắc `3W` cho xung nhịp SPI/SDIO/RMII và đặt điện trở dập phản xạ nối tiếp $22\,\Omega - 33\,\Omega$ ngay sát chân phát (`TX/CLK`) của MCU.

## 5. Nguồn Tham Khảo Chính Thức
- KiCad PCB Calculator & Transmission Line Docs: https://docs.kicad.org/8.0/en/pcb_calculator/pcb_calculator.html
