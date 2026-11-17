# Chống Nhiễu Điện Từ (EMI/EMC) & Bảo Vệ Đường Nguồn Ô Tô (CISPR 25 / ISO 7637-2)

> Mức kiểm chứng: tài liệu tham khảo kỹ thuật tương thích điện từ; cần đo kiểm tại phòng đo buồng tối bán tiêu âm (Semi-Anechoic Chamber) để chứng nhận hợp chuẩn thương mại.

## 1. Nguyên Lý Tối Thiểu Hóa Diện Tích Vòng Dòng Hồi Tiếp (`Return Current Loop`)

Ở tần số thấp ($< 10\,\text{kHz}$), dòng điện hồi tiếp chọn đường có **điện trở $R$ nhỏ nhất**; nhưng ở tần số cao ($> 1\,\text{MHz}$, bao gồm sườn xung PWM/SPI/UART nhanh), dòng hồi tiếp chọn đường có **cảm kháng $L$ nhỏ nhất** — tức bám ngay sát bên dưới đường mạch đi trên mặt phẳng đồng tham chiếu GND:
- Tuyệt đối không xẻ rãnh mặt phẳng GND cắt ngang dưới các đường xung nhịp SPI, I2S, RMII, CAN hay USB.
- Nếu buộc phải tách `AGND` (tương tự) và `DGND` (số), dùng **một mặt phẳng GND liền khối duy nhất** và phân vùng vị trí đặt linh kiện riêng biệt ở hai phía bo mạch thay vì cắt đứt đồng bằng cầu nối 0 Ohm dễ tạo ăng-ten khe (*slot antenna*).

## 2. Chuỗi Bảo Vệ Đầu Vào Nguồn 12V/24V Công Nghiệp & Ô Tô

Đường nguồn ắc-quy xe hoặc tủ điện công nghiệp thường xuyên chịu xung ngược cực, gai áp cảm ứng cuộn dây rơ-le và xung *Load Dump* ($+35\,\text{V}$ đến $+65\,\text{V}$ theo **ISO 7637-2**). Cấu trúc mạch đầu vào 4 lớp chuẩn:

```text
[V_IN 12V/24V] ──> [Cầu chì tự phục hồi PTC] ──┬──> [P-MOSFET Chống Ngược Cực] ──> [Mạch Lọc Pi: C1 - L/FB - C2] ──> [Buck IC 40V+]
                                               │
                                        [TVS Diode SMBJ26CA / SM8S24A]
                                               │
                                             [GND]
```

1. **TVS Diode công suất (`SMBJ` / `SM8S`):** Đặt ngay sát cọc nguồn vào với đường nối ngắn thẳng ra tụ/GND để kẹp xung quá áp và xung tĩnh điện **ISO 10605** ($\pm 8\,\text{kV}$ tiếp xúc, $\pm 15\,\text{kV}$ không khí).
2. **Chống ngược cực tổn hao thấp:** Dùng P-MOSFET (hoặc Ideal Diode Controller) thay cho diode chỉnh lưu thường khi dòng tải $> 1\,\text{A}$ để không rơi áp $0.7\,\text{V}$ gây nóng mạch.
3. **Bộ lọc thông thấp $\pi$-Filter & Common-Mode Choke:** Giảm nhiễu dẫn (*Conducted Emission*) từ tần số đóng cắt của nguồn xung Buck dội ngược ra dây nguồn xe theo chuẩn **CISPR 25**.
4. **Dập xung cảm ứng tại cơ cấu chấp hành:** Mọi cuộn hút rơ-le, van từ (*solenoid*) đều phải mắc song song diode dập xung ngược (*Flyback Diode*) ngay tại chân cuộn dây.

## 3. Bảo Vệ Các Cổng Giao Tiếp Ngoại Vi (CAN, RS485, Cảm Biến Dây Dài)
- Gắn diode TVS chuyên dụng điện dung thấp (ví dụ `PESD2CAN` cho hai dây `CAN_H / CAN_L` hoặc `SM712` bất đối xứng `-7V / +12V` cho dây `RS485 A/B`) kết hợp cuộn lọc đồng pha (*Common-Mode Choke* $51\text{–}100\,\mu\text{H}$).

## 4. Nguồn Tham Khảo Chính Thức
- Texas Instruments Automotive Cranking and Load-Dump Protection Guide: https://www.ti.com/lit/an/snva681a/snva681a.pdf
