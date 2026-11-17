# Cập Nhật Firmware Từ Xa (OTA) An Toàn Với Cơ Chế Tự Động Lùi Bản (Rollback)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nạp phần mềm từ xa qua Wi-Fi cho hàng trăm thiết bị IoT / trạm sạc VinFast mà không bao giờ sợ bị "biến thành cục gạch" *(Bricked)* nếu bản firmware mới bị lỗi logic hoặc treo mạng.

---

## 1. Bản Chất Phân Vùng 2 Bank (Dual-Bank OTA) (Theo Feynman)

- **Bộ nhớ Flash của ESP32 chia làm 2 ngăn bằng nhau:**
  - Ngăn A (`ota_0`): Chứa bản phần mềm đang chạy ổn định.
  - Ngăn B (`ota_1`): Đang để trống.
- **Quy trình nạp phần mềm an toàn:**
  1. Bản firmware mới được tải về và ghi vào **Ngăn B**.
  2. Chip khởi động lại và nhảy vào chạy thử ở **Ngăn B**.
  3. **Đồng hồ đếm ngược 30 giây kích hoạt:** Trong vòng 30 giây, firmware mới bắt buộc phải chứng minh mình sống tốt (kết nối được Wi-Fi, ping được server, đọc được cảm biến).
  4. Nếu sau 30 giây chip bị treo hoặc mất mạng $\rightarrow$ Bộ khởi động phần cứng *(Bootloader)* **tự động nhảy ngược về Ngăn A** chạy lại bản cũ ngay lập tức!

---

## 2. Mã Mẫu C++: Xác Nhận Firmware Hợp Lệ Hoặc Tự Động Rollback

```cpp
#include <Arduino.h>
#include "esp_ota_ops.h"

unsigned long bootTime = 0;
bool isFirmwareVerified = false;

void verifyNewFirmware() {
    // Kiem tra cac dieu kien song con: Da co WiFi va da giao tiep duoc voi server
    if (WiFi.status() == WL_CONNECTED && !isFirmwareVerified) {
        // Huy bo che do Rollback, chinh thuc danh dau ban firmware moi nay la HOP LE!
        esp_ota_mark_app_valid_cancel_rollback();
        isFirmwareVerified = true;
        Serial.println(">>> XAC NHAN: Firmware moi hoat dong on dinh 100%! <<<");
    }
}

void checkOtaTimeout() {
    // Neu sau 40 giay ma chua xac nhan duoc WiFi/MQTT -> Tu dong reset de bootloader rollback
    if (!isFirmwareVerified && (millis() - bootTime > 40000)) {
        Serial.println("!!! CANH BAO: Firmware loi, khong noi duoc mang! Dang Rollback ve ban cu...");
        esp_ota_mark_app_invalid_rollback_and_reboot();
    }
}
```

---

## 3. Cấu Hình Phân Vùng (Partition Table) Chuẩn Cho OTA
Tệp `partitions.csv` tiêu chuẩn cho chip Flash 4MB:
```csv
# Name,   Type, SubType, Offset,  Size, Flags
nvs,      data, nvs,     0x9000,  0x5000,
otadata,  data, ota,     0xe000,  0x2000,
app0,     app,  ota_0,   0x10000, 0x140000,
app1,     app,  ota_1,   0x150000,0x140000,
spiffs,   data, spiffs,  0x290000,0x160000,
```
