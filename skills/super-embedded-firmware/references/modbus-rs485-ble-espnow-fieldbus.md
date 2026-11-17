# Truyền Thông Công Nghiệp Modbus RTU (RS485) & Kết Nối Nội Bộ ESP-NOW / BLE

> Mức kiểm chứng: tài liệu tham khảo kỹ thuật truyền thông nhúng; kiểm tra sơ đồ chân module thu phát MAX485 và trở kháng đường dây trước khi đấu nối.

## 1. Giao Tiếp Modbus RTU Qua Đường Vi Sai RS485 (`MAX485` / `SP3485`)

Trong nhà máy và trạm quan trắc (đồng hồ điện năng, cảm biến nhiệt ẩm công nghiệp, biến tần PLC), **RS485 + Modbus RTU** là chuẩn phổ biến nhất nhờ truyền xa tới $1200\,\text{m}$ chống nhiễu vi sai:
- **Mức áp an toàn với ESP32 (`3.3V`):** Ưu tiên dùng vi mạch **`SP3485` hoặc `MAX3485` (nguồn 3.3V)** nối thẳng vào UART2 (`GPIO 16 RX2`, `GPIO 17 TX2`). Nếu dùng module `MAX485` chạy nguồn `5V`, chân `RO` xuất `5V` bắt buộc phải đi qua cầu phân áp trước khi vào chân `RX` của ESP32.
- **Điều khiển hướng bán song công (`DE` & `/RE`):** Nối chung hai chân `DE` và `/RE` vào một chân GPIO điều khiển hướng (ví dụ `GPIO 4`):
  1. Kéo `HIGH` để phát khung lệnh.
  2. Gọi `Serial2.write(frame, len)` **và bắt buộc gọi `Serial2.flush()`** đợi thanh ghi dịch phần cứng đẩy hết bit dừng cuối cùng ra dây A/B rồi mới kéo `LOW` chuyển về chế độ thu! Hạ chân `DE` sớm hơn sẽ cắt cụt 1–2 byte CRC cuối khung.
- **Khoảng lặng phân tách khung (`3.5 character times`):** Với tốc độ `9600 bps` (11 bit/ký tự), khoảng nghỉ giữa hai khung tối thiểu là $\approx 4.0\,\text{ms}$. Gắn trở đầu cuối $120\,\Omega$ ở hai thiết bị đầu và cuối tuyến cáp xoắn đôi.

```cpp
#include <Arduino.h>

constexpr int PIN_RS485_DIR = 4;

void rs485SendFrame(HardwareSerial& port, const uint8_t* buf, size_t len) {
    digitalWrite(PIN_RS485_DIR, HIGH);
    delayMicroseconds(50);          // Ổn định bộ lái đường dây vi sai
    port.write(buf, len);
    port.flush();                   // Đợi bit cuối cùng rời thanh ghi dịch UART
    delayMicroseconds(50);
    digitalWrite(PIN_RS485_DIR, LOW);
}
```

## 2. Mạng Cảm Biến Nội Bộ Tốc Độ Cao Không Cần Router Với `ESP-NOW` & `NimBLE`
- **`ESP-NOW` (Độ trễ $1\text{–}3\,\text{ms}$, tối đa 250 bytes/gói):** Lý tưởng cho nút bấm khẩn cấp, tay cầm điều khiển hoặc cụm cảm biến gửi về 1 cổng trung tâm (*Gateway*). Lưu ý: nếu Gateway đồng thời kết nối WiFi tới MQTT Broker, các node con phải đặt **cùng kênh tần số WiFi (`WiFi channel`)** với router của Gateway và bật mã hóa `CCMP-128` (`PMK`/`LMK`).
- **`NimBLE` (Thay thế thư viện Bluedroid BLE mặc định):** Tiết kiệm hơn `100 KB SRAM` và giảm một nửa dung lượng Flash trên ESP32 khi cần phát beacon hoặc cấu hình thông số WiFi qua điện thoại.

## 3. Nguồn Tham Khảo Chính Thức
- Modbus Application Protocol Specification: https://modbus.org/specs.php
- ESP-NOW Wireless Communication Guide: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_now.html
