# Biên Dịch Dòng Lệnh & Kiểm Thử Tự Động Firmware (PlatformIO CLI, ESP-IDF v5 & Unity HIL)

> Mức kiểm chứng: tài liệu tham khảo dựa trên tài liệu chính thức PlatformIO và Espressif ESP-IDF; kiểm tra tên board và cổng COM thực tế trước khi nạp mạch.

## 1. Kiến Trúc Tách Lớp Phần Cứng (`HAL Abstraction`) Để Chạy Unit Test Trên Máy Tính

Để AI Agent có thể tự viết code C/C++ nhúng và tự kiểm thử ngay trên máy tính mà không cần cắm mạch vật lý ở mọi bước sửa lỗi, mã nguồn phải tách thành 2 lớp:
- **`lib/domain_logic/` (C/C++ thuần không phụ thuộc thanh ghi):** Bộ lọc Kalman, bộ điều khiển PID, đóng gói khung truyền Modbus/CAN, máy trạng thái OTA — chạy kiểm thử tức thì trên môi trường `native` của PC trong `< 2 giây`.
- **`src/hal_esp32/` (Lớp ghép nối phần cứng):** Chỉ chứa lệnh gọi `gpio_set_level`, `twai_transmit`, `adc1_get_raw`.

## 2. Cấu Hình `platformio.ini` Hỗ Trợ Song Song Mạch Thật & Kiểm Thử `native`

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = arduino
monitor_speed = 115200
build_flags =
    -Wall
    -Wextra
    -DCORE_DEBUG_LEVEL=3
check_tool = cppcheck, clangtidy
check_flags =
    cppcheck: --enable=warning,performance,portability

[env:native_test]
platform = native
test_framework = unity
build_flags =
    -std=c++17
    -DUNIT_TEST_NATIVE
```

## 3. Mẫu Kiểm Thử Tự Động Bằng Framework `Unity` (`test/test_ringbuffer/test_main.cpp`)

```cpp
#include <unity.h>
#include <stdint.h>

// Hàm tính CRC-16 chuẩn công nghiệp tách độc lập khỏi phần cứng UART
uint16_t calc_crc16(const uint8_t* data, uint16_t length) {
    uint16_t crc = 0xFFFF;
    for (uint16_t pos = 0; pos < length; pos++) {
        crc ^= static_cast<uint16_t>(data[pos]);
        for (int bit = 0; bit < 8; bit++) {
            crc = (crc & 0x0001) ? ((crc >> 1) ^ 0xA001) : (crc >> 1);
        }
    }
    return crc;
}

void setUp(void) {}
void tearDown(void) {}

void test_modbus_crc16_known_vector(void) {
    const uint8_t frame[] = {0x01, 0x03, 0x00, 0x00, 0x00, 0x02};
    TEST_ASSERT_EQUAL_HEX16(0x0BC4, calc_crc16(frame, sizeof(frame)));
}

int main(int argc, char** argv) {
    UNITY_BEGIN();
    RUN_TEST(test_modbus_crc16_known_vector);
    return UNITY_END();
}
```

## 4. Chuỗi Lệnh Kiểm Chứng Chuẩn Trước Khi Bàn Giao Code Nhúng
- Kiểm tra tĩnh phát hiện tràn mảng và biến chưa khởi tạo: `pio check -e esp32dev`
- Chạy kiểm thử đơn vị logic trên máy tính: `pio test -e native_test`
- Biên dịch kiểm tra dung lượng RAM/Flash cho ESP32: `pio run -e esp32dev` (hoặc `idf.py size-components` với ESP-IDF v5).

## 5. Nguồn Tham Khảo Chính Thức
- PlatformIO Unit Testing & Unity Guide: https://docs.platformio.org/en/latest/advanced/unit-testing/index.html
- Espressif ESP-IDF Build System: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-guides/build-system.html
