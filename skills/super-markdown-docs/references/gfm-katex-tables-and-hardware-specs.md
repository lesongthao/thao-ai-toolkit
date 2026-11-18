# Kỹ Thuật GFM Alerts, Toán Học KaTeX & Bảng Thông Số Phần Cứng / API

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [GitHub Flavored Markdown Spec](https://github.github.com/gfm/) · [Agent Skills Specification](https://agentskills.io/specification)

---

## 1. Hệ 5 Hộp Cảnh Báo Chuẩn GitHub (*GFM Alerts*)

Chỉ dùng hộp cảnh báo cho thông tin thực sự quan trọng; **tuyệt đối không đặt hai hộp cảnh báo liên tiếp nhau** (phải có đoạn văn hoặc bảng ngăn cách) và không lồng hộp cảnh báo vào trong danh sách con:

- `> [!NOTE]` — Ngữ cảnh nền tảng, phiên bản phần mềm hoặc phạm vi áp dụng.
- `> [!TIP]` — Mẹo tối ưu tốc độ cài đặt (`uv`), giảm bộ nhớ hoặc tiết kiệm băng thông.
- `> [!IMPORTANT]` — Điều kiện tiên quyết bắt buộc phải làm trước khi chạy lệnh.
- `> [!WARNING]` — Tương thích ngược, thay đổi cấu hình dễ gây gián đoạn dịch vụ.
- `> [!CAUTION]` — Rủi ro cháy hỏng phần cứng (quá áp `5V` vào chân `3.3V`), mất dữ liệu hoặc lộ khóa bí mật!

---

## 2. Quy Chuẩn Viết Công Thức Toán Học KaTeX Không Lệch Cú Pháp

1. **Thoát ký tự đô-la tiền tệ (`\$`):** Hai dấu `$` không thoát trong cùng một đoạn văn sẽ biến toàn bộ chữ ở giữa thành công thức toán bị dính liền! Khi viết giá tiền hoặc chi phí API trong câu văn, luôn viết `\$0.15 / 1M tokens`. Nếu nằm trong cặp dấu huyền mã nguồn (`` `$HOME` ``), viết dấu `$` bình thường không cần gạch chéo ngược.
2. **Chỉ dùng KaTeX cho công thức đa biến thực thụ:** Các phép so sánh đơn lẻ viết chữ thường hoặc mã nguồn (`P95 <= 250 ms`, `3.3V`, `O(N log N)`). Các công thức thuật toán (như trộn hạng *Reciprocal Rank Fusion — RRF*, hiệu chỉnh *Rogan–Gladen*, bộ điều khiển *PID*) đặt riêng trên dòng hiển thị `$$...$$`:

$$
\text{RRF}(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)}, \quad k = 60
$$

---

## 3. Bốn Mẫu Bảng Kỹ Thuật Chuẩn Mực Theo Lĩnh Vực Của Anh Thao

### Mẫu A — Bảng Đấu Nối Chân Vi Điều Khiển (*Hardware Pinout & Voltage Table*)
Luôn căn phải cột số/điện áp (`---:`) và cảnh báo các chân đặc biệt của ESP32 (như chân chỉ đọc `GPIO 34–39` hoặc chân `ADC2` xung đột Wi-Fi):

| Chức năng ngoại vi | Chân ESP32-WROOM | Giao thức | Mức logic (V) | Trở kéo / Lưu ý an toàn mạch |
| :--- | :---: | :---: | ---: | :--- |
| Cảm biến dòng INA219 SDA | `GPIO 21` | I2C | `3.3V` | Trở kéo lên `4.7 kΩ` lên nguồn `3.3V` |
| Cảm biến dòng INA219 SCL | `GPIO 22` | I2C | `3.3V` | Tần số xung nhịp `400 kHz` (Fast Mode) |
| Đo điện áp phân áp Pin | `GPIO 34` (`ADC1_CH6`) | Analog | `0.0 – 3.1V` | Chân chỉ ngõ vào (*Input-only*), không có trở kéo nội |
| Rơ-le cắt tải khẩn cấp | `GPIO 26` | Digital Out | `3.3V` | Kích qua Opto cách ly; mặc định mức thấp (`LOW`) khi khởi động |

### Mẫu B — Bảng Định Nghĩa Thanh Ghi / Khung Truyền (*Modbus / CAN Frame Layout*)

| Byte / Thanh ghi | Tên trường (`Field`) | Kiểu dữ liệu | Hệ số tỷ lệ (`Scale`) | Đơn vị | Dải hợp lệ |
| :---: | :--- | :---: | ---: | :---: | ---: |
| `0x0000` | `pack_voltage_raw` | `uint16` (Big-Endian) | `0.01` | `V` | `28.00 – 58.80` |
| `0x0001` | `pack_current_raw` | `int16` (Bù 2) | `0.1` | `A` | `-150.0 – +150.0` |
| `0x0002` | `max_cell_temp_raw` | `int16` | `0.1` | `°C` | `-20.0 – +85.0` |

### Mẫu C — Bảng Hợp Đồng Giao Tiếp API (*Backend Endpoint Contract*)

| Phương thức & Đường dẫn | Quyền yêu cầu | Đầu vào chính (`Pydantic Schema`) | Mã thành công | Mã lỗi nghiệp vụ cần xử lý |
| :--- | :---: | :--- | :---: | :--- |
| `POST /api/v1/devices/{id}/cutoff` | `operator`, `admin` | `CutoffCommand(reason, confirm_token)` | `202 Accepted` | `403` (thiếu quyền), `409` (thiết bị ngoại tuyến), `422` (thiếu mã xác nhận) |

### Mẫu D — Khối Thu Gọn Nhật Ký Hoặc JSON Dài (`<details>`)
Khi cần đính kèm mẫu gói tin JSON dài trên 25 dòng hoặc nhật ký lỗi chi tiết mà không làm đứt mạch đọc tài liệu, bọc gọn trong thẻ `<details>` có dòng trống bao quanh khối mã.
