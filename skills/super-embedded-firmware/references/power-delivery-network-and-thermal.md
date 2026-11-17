# Cẩm Nang Mạng Phân Phối Nguồn & Tản Nhiệt (PDN & Thermal Design)

> Mức kiểm chứng: tài liệu tham khảo kỹ thuật nguồn và nhiệt mạch điện tử; đối chiếu datasheet nhiệt trở $\theta_{JA}$ của linh kiện thực tế trước khi chốt diện tích đồng.

## 1. Trở Kháng Mục Tiêu Của Mạng Nguồn (`Target Impedance`)

Khi vi điều khiển bật phát WiFi (ESP32 ăn dòng đỉnh $\sim 350\text{–}500\,\text{mA}$ trong vài micro-giây) hoặc NPU biên kích hoạt tính toán, mạng cấp nguồn phải có trở kháng thấp hơn ngưỡng mục tiêu để không làm sụt áp gây `Brownout Reset`:

$$Z_{\text{target}} = \frac{V_{\text{dd}} \times \text{Ripple}_{\%}}{I_{\text{transient}}}$$

- **Ví dụ thực tế:** Nguồn $V_{\text{dd}} = 3.3\,\text{V}$, độ sụt áp cho phép $3\%$ ($0.099\,\text{V}$), bước nhảy dòng $I_{\text{transient}} = 0.5\,\text{A} \Rightarrow Z_{\text{target}} = 0.198\,\Omega$. Với lõi NPU/SoC chạy $1.0\,\text{V}$ nhảy dòng $3\,\text{A}$, $Z_{\text{target}}$ giảm xuống chỉ còn $10\,\text{m}\Omega$.

## 2. Phối Hợp Đa Tầng Tụ Giải Ghép & Lưu Ý Suy Giảm Điện Dung DC Bias

- **Tầng nguồn vào (`< 100 kHz`):** Tụ Polymer hoặc Electrolytic ESR thấp `47 uF – 220 uF` giữ áp khi đóng tải lớn.
- **Tầng cục bộ cạnh cụm chip (`100 kHz – 10 MHz`):** Tụ gốm MLCC `10 uF` + `1 uF` loại điện môi **`X5R` hoặc `X7R`** (tuyệt đối tránh `Y5V`), chọn điện áp định mức $\ge 2\times V_{\text{dd}}$ vì tụ MLCC gói nhỏ bị mất $40\text{–}60\%$ điện dung thực tế dưới áp phân cực một chiều (*DC Bias Derating*).
- **Tầng sát chân VDD (`> 10 MHz`):** Tụ `100 nF` gói `0402` đặt cách chân cấp nguồn của IC $< 1.5\,\text{mm}$, nối thẳng xuống mặt phẳng GND bằng lỗ via riêng (không đi vòng qua dây mảnh dài gây cảm kháng ký sinh $L_{\text{ESL}}$).

## 3. Tính Toán Nhiệt Trở & Thiết Kế Ma Trận Lỗ Tản Nhiệt (`Thermal Vias`)

Nhiệt độ tiếp giáp bán dẫn $T_J$ phải giữ an toàn dưới trần định mức (thường $T_{J,\max} = 125^\circ\text{C}$, mục tiêu thiết kế bền bỉ $\le 95^\circ\text{C}$):

$$T_J = T_{\text{ambient}} + P_{\text{diss}} \times \theta_{JA}$$

```python
from __future__ import annotations


def junction_temp_c(v_in: float, v_out: float, i_load_a: float, t_ambient_c: float = 45.0, theta_ja_cw: float = 45.0) -> dict[str, float | bool]:
    """Tính công suất tỏa nhiệt của IC ổn áp tuyến tính LDO và kiểm tra ngưỡng an toàn nhiệt."""
    p_watts = max(0.0, (v_in - v_out) * i_load_a)
    t_j = t_ambient_c + p_watts * theta_ja_cw
    return {"power_w": round(p_watts, 3), "junction_c": round(t_j, 1), "safe_under_100c": t_j <= 100.0}
```

- **Quy tắc thực tế:** Nếu hạ từ $12\,\text{V}$ xuống $3.3\,\text{V}$ với dòng $> 150\,\text{mA}$ ($P \approx 1.3\,\text{W}$), LDO gói SOT-223 sẽ nóng vượt $105^\circ\text{C}$ — bắt buộc chuyển sang mạch nguồn xung **Buck SMPS** ở tầng đầu, rồi mới qua LDO nhiễu thấp nếu cần cấp nguồn ADC.
- Dưới bụng tản nhiệt `Exposed Pad (EPAD)` của QFN/Buck IC: đặt lưới `3x3` hoặc `4x4` lỗ via đường kính lỗ khoan `0.3 mm`, bước lưới `1.0 – 1.2 mm` nối thông xuống mảng đồng lớp đáy.

## 4. Nguồn Tham Khảo Chính Thức
- Texas Instruments Semiconductor and IC Package Thermal Metrics (SPRA953): https://www.ti.com/lit/an/spra953d/spra953d.pdf
