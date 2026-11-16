# Chống Nhiễu Điện Từ (EMI/EMC) & Quy Chuẩn Ô Tô CISPR 25

> **Mục tiêu:** Đảm bảo mạch điện tử không phát ra bức xạ sóng gây nhiễu cho các thiết bị khác (EMI) và không bị treo khi gặp phóng tĩnh điện hoặc sét lan truyền (EMC) theo tiêu chuẩn linh kiện ô tô CISPR 25 và ISO 7637-2.

---

## 1. Bản Chất Của Vòng Lặp Dòng Điện Hồi Tiếp (Return Path) (Theo Feynman)

- **Nguyên lý vật lý bất biến:** Dòng điện chạy từ cực dương sang tải, rồi **bắt buộc phải quay trở về cực âm (GND)** thành một vòng khép kín.
- **Quy tắc diện tích vòng lặp (Loop Area):**
  - Diện tích của vòng khép kín càng lớn $\rightarrow$ Nó biến thành một **chiếc ăng-ten phát sóng vô tuyến cực mạnh** phát tán bức xạ nhiễu khắp nơi!
  - **Bí kíp của chuyên gia:** Ép đường dòng điện hồi tiếp trên mặt phẳng đất (GND) chạy ngay sát dưới chân đường tín hiệu đi $\rightarrow$ Diện tích vòng lặp co về gần bằng $0$ $\rightarrow$ Bức xạ triệt tiêu hoàn toàn!

---

## 2. Các Biện Pháp Bảo Vệ Phần Cứng Chống Sốc Điện

1. **Đi-ốt triệt tiêu điện áp đột biến TVS (Transient Voltage Suppressor):**
   - Đặt ngay sát chân cổng kết nối vào bo mạch (cổng USB, chân CAN Bus, giắc cắm cảm biến).
   - Khi có phóng tĩnh điện tay người (ESD lên tới $8000\text{V}$), TVS xả thẳng dòng xung xuống vỏ mass trong vài nano-giây, bảo vệ chip vi điều khiển không bị nổ.
2. **Hạt từ lọc nhiễu Ferrite Bead:**
   - Đặt trên đường cấp nguồn của khối vô tuyến Wi-Fi/Bluetooth hoặc bộ chuyển đổi tín hiệu tương tự sang số ADC để chặn nhiễu cao tần từ nguồn xung SMPS.
3. **Tụ lọc giải mã (Decoupling Capacitors):**
   - Mỗi chân cấp nguồn VDD của vi điều khiển bắt buộc phải có 1 tụ gốm $100\text{nF}$ đặt cách chân chip dưới $2\text{mm}$, kết hợp 1 tụ hóa $10\mu\text{F}$ đệm nguồn.

---

## 3. Tiêu Chuẩn Thử Nghiệm Kiểm Định Sản Xuất
- **Khả năng miễn nhiễm phóng tĩnh điện (ESD Immunity ISO 10605):** Chịu được phóng điện tiếp xúc $\pm 4\text{kV}$ và phóng điện qua không khí $\pm 8\text{kV}$ mà không bị reset máy.
- **Xung quá áp trên đường nguồn ô tô (ISO 7637-2 Pulse 5a/5b Load Dump):** Chịu được xung áp tăng đột biến lên tới $35\text{V} - 40\text{V}$ khi ắc-quy ô tô bị ngắt đột ngột trong khi máy phát điện đang quay.
