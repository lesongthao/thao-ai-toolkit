# Thiết Kế Khối Nguồn Hạ Áp: Nguồn Xung (SMPS Buck) vs. Nguồn Tuyến Tính (LDO)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Tính toán và thiết kế hệ thống cấp nguồn điện áp ổn định, hiệu suất cao (>90%) cho chip xử lý AI và vi điều khiển từ nguồn ắc-quy 12V/24V xe hơi hoặc cổng USB 5V.

---

## 1. So Sánh Nguồn Xung Buck Converter Và Nguồn Tuyến Tính LDO (Theo Feynman)

| Tiêu Chí Kỹ Thuật | Nguồn Tuyến Tính (LDO) | Nguồn Xung (SMPS Buck Converter) |
| :--- | :--- | :--- |
| **Bản chất hoạt động** | Giống như một biến trở tự động "đốt cháy" lượng điện áp thừa thành nhiệt năng. | Giống như một công tắc điện tử đóng ngắt cực nhanh (hàng trăm kHz) kết hợp cuộn cảm và tụ điện để tích trữ năng lượng. |
| **Hiệu suất năng lượng** | Rất thấp khi chênh lệch áp lớn: $\eta \approx \frac{V_{out}}{V_{in}}$ (Hạ từ 12V xuống 3.3V hiệu suất chỉ còn $27\%$, $73\%$ biến thành nhiệt làm nóng bỏng bo mạch!). | Rất cao: Thường đạt từ **$88\% - 95\%$**, hầu như không bị nóng bo mạch. |
| **Độ sạch của điện áp** | Cực kỳ sạch, không có sóng gợn (Ripple $< 20\mu\text{V}$). | Có sóng gợn cao tần do chuyển mạch (Ripple $20\text{mV} - 50\text{mV}$). |
| **Ứng dụng khuyên dùng** | Cấp nguồn cho ADC đo cảm biến nhạy cảm, khối âm thanh, mạch RF thu phát. | Hạ áp chính từ 12V/24V xuống 5V/3.3V nuôi CPU và vi điều khiển tải dòng lớn. |

---

## 2. Kiến Trúc Khối Nguồn Hai Tầng Kết Hợp (Two-Stage Architecture)

Để vừa đạt hiệu suất cao vừa có điện áp siêu sạch cho cảm biến xe:

```text
[Nguồn vào 12V Ô tô] 
        │
        ▼
[Tầng 1: Buck Converter (Ví dụ: LM2596 / MP2315)] ---> Hiệu suất 92%, ra 3.8V dòng 2A
        │
        ├────────────────────────────> [Nuôi ESP32, Camera, Động cơ Servo]
        │
        ▼
[Tầng 2: Ultra-Low Noise LDO (Ví dụ: ME6211 / AMS1117-3.3)] ---> Ra 3.3V phẳng lì
        │
        └────────────────────────────> [Nuôi cảm biến nhiệt độ ADC, IMU góc nghiêng]
```

---

## 3. Quy Tắc Bố Trí Linh Kiện (Layout Guideline) Cho Nguồn Xung Buck
1. **Vòng lặp đóng ngắt (Hot Loop):** Đường nối giữa Chân Switch $\rightarrow$ Cuộn cảm $\rightarrow$ Tụ xuất $\rightarrow$ GND phải càng ngắn và diện tích càng nhỏ càng tốt.
2. **Cách ly cuộn cảm:** Đặt cuộn cảm nguồn xa ăng-ten Wi-Fi/Bluetooth ít nhất $15\text{mm}$ để từ trường không làm giảm độ nhạy thu sóng.
