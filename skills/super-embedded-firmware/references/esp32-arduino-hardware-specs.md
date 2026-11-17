# Cẩm Nang Ghép Nối Phần Cứng ESP32 & Arduino Uno Chuẩn Xác

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Dành riêng cho bàn làm việc kỹ sư:** Hướng dẫn kết nối chân GPIO, nguồn điện, chống cháy chip và code mẫu tối ưu trên ESP32-WROOM và Arduino Uno.

---

## 1. Bản Đồ Chân & Cảnh Báo Sống Còn Trên ESP32-WROOM

ESP32 chạy ở mức điện áp logic **3.3V**. Cấp điện áp 5.0V vào chân GPIO sẽ gây hỏng vĩnh viễn chip vi điều khiển!

### A. Chân Khởi Động Nhạy Cảm (Strapping Pins)
Các chân này quyết định chip có khởi động được vào chương trình hay không:
- **GPIO 0:** Mức HIGH khi chạy bình thường. Kéo xuống LOW khi nạp code bootloader (nút BOOT trên bo mạch).
- **GPIO 2:** Phải thả nổi (Floating) hoặc kéo LOW khi khởi động để vào chế độ nạp flash đúng.
- **GPIO 12:** Điều khiển mức áp bộ nhớ Flash. Không treo điện trở kéo lên 3.3V ở chân này lúc cấp nguồn.
- **GPIO 15:** Xuất log debug ra cổng Serial lúc khởi động.

### B. Chân Chỉ Đọc (Input-Only Pins)
- **GPIO 34, 35, 36 (VP), 39 (VN):** Chỉ có thể làm đầu vào (Input), không có transistor kéo lên/xuống nội bộ (`INPUT_PULLUP` không hoạt động). Cần gắn điện trở ngoài $10k\Omega$ nếu dùng nút bấm.

### C. Quy Tắc ADC Khi Bật Sóng Wi-Fi
- **ADC2** (gồm GPIO 0, 2, 4, 12, 13, 14, 15, 25, 26, 27) sẽ **bị vô hiệu hóa** ngay khi kích hoạt Wi-Fi hoặc Bluetooth.
- **Bắt buộc dùng ADC1** để đọc cảm biến analog (biến trở, cảm biến ánh sáng, cảm biến khí ga):
  - `GPIO 32`, `GPIO 33`, `GPIO 34`, `GPIO 35`, `GPIO 36`, `GPIO 39`.

---

## 2. Giao Tiếp Arduino Uno (5V) Với ESP32 (3.3V) An Toàn

Arduino Uno hoạt động ở logic 5V, trong khi ESP32 ở 3.3V.

```text
[Arduino TX: 5V] ---> [ R1: 1kΩ ] ---> [ Điểm giữa: 3.3V ] ---> [ ESP32 RX ]
                                             |
                                        [ R2: 2kΩ ]
                                             |
                                           [ GND ]
```

- **Từ ESP32 TX (3.3V) sang Arduino RX:** Nối thẳng an toàn, vì Arduino nhận diện tín hiệu $> 3.0V$ là mức HIGH (Logic 1).
- **Từ Arduino TX (5.0V) sang ESP32 RX:** Bắt buộc dùng cầu phân áp điện trở ($R_1 = 1k\Omega$, $R_2 = 2k\Omega$) hoặc mạch đệm chuyển mức logic BSS138.
- **Quy tắc chung GND:** Hai bo mạch bắt buộc phải nối chung chân GND để có cùng mức điện thế chuẩn.

---

## 3. Code Mẫu ESP32 Đọc Cảm Biến Đa Nhiệm Không Nghẽn (Non-Blocking)

Mẫu code viết theo chuẩn FreeRTOS trên Arduino IDE hoặc PlatformIO:

```cpp
#include <Arduino.h>

// Định nghĩa chân phần cứng chuẩn xác cho ESP32
#define PIN_LED_STATUS    2   // Đèn LED tích hợp trên bo ESP32
#define PIN_SENSOR_ANALOG 34  // Thuộc ADC1, đọc an toàn ngay cả khi bật WiFi
#define PIN_RELAY_CONTROL 18  // Điều khiển relay qua transistor/optocoupler

void setup() {
    Serial.begin(115200);
    pinMode(PIN_LED_STATUS, OUTPUT);
    pinMode(PIN_RELAY_CONTROL, OUTPUT);
    pinMode(PIN_SENSOR_ANALOG, INPUT);
    
    digitalWrite(PIN_RELAY_CONTROL, LOW); // Mặc định tắt relay an toàn
    Serial.println("ESP32 khoi dong thanh cong - San sang doc cam bien!");
}

unsigned long lastReadTime = 0;
const unsigned long READ_INTERVAL_MS = 500; // Đọc mỗi 500ms không dùng hàm delay()

void loop() {
    unsigned long currentMillis = millis();
    
    // Đọc cảm biến không nghẽn CPU (Non-blocking Timer)
    if (currentMillis - lastReadTime >= READ_INTERVAL_MS) {
        lastReadTime = currentMillis;
        
        int rawValue = analogRead(PIN_SENSOR_ANALOG);
        float voltage = (rawValue / 4095.0f) * 3.3f;
        
        Serial.printf("Gia tri ADC: %d | Dien ap: %.2fV\n", rawValue, voltage);
        
        // Nhấp nháy LED báo hiệu hệ thống sống
        digitalWrite(PIN_LED_STATUS, !digitalRead(PIN_LED_STATUS));
    }
}
```
