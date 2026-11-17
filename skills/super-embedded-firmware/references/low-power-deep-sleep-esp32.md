# Tiết Kiệm Năng Lượng & Chế Độ Ngủ Sâu (ESP32 Deep Sleep)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Giảm dòng điện tiêu thụ của thiết bị IoT chạy pin từ 120mA xuống dưới 10µA bằng chế độ ngủ sâu *(Deep Sleep)*, thức giấc định kỳ theo đồng hồ RTC hoặc khi có nút bấm ngắt ngoài *(EXT0/EXT1 Wakeup)*.

---

## 1. Bản Chất Các Chế Độ Ngủ Của ESP32 (Theo Feynman)

- **Chế độ hoạt động bình thường (Active Mode):** Cả 2 nhân CPU 240MHz, bộ thu phát Wi-Fi và Bluetooth đều "thức" $\rightarrow$ Dòng ăn khoảng $80\text{mA} - 240\text{mA}$. Viên pin 2000mAh sẽ cạn sạch trong vòng chưa đầy 1 ngày!
- **Chế độ ngủ sâu (Deep Sleep):** Giống như **tắt hết đèn, khóa cửa và đi ngủ**:
  - Tắt hoàn toàn 2 nhân CPU chính, tắt sóng Wi-Fi và RAM thông thường.
  - Chỉ duy trì duy nhất **bộ đồng hồ RTC *(Real-Time Clock)*** tiêu thụ dòng cực nhỏ $(< 10\mu\text{A})$.
  - Viên pin 2000mAh có thể nuôi thiết bị hoạt động ổn định từ **6 tháng đến 2 năm trời**!

---

## 2. Mã Mẫu C++: Đánh Thức Bằng Bộ Định Thời RTC & Nút Bấm GPIO

```cpp
#include <Arduino.h>

// Thời gian ngủ sâu: 30 phút (Chuyển sang micro-giây: 30 * 60 * 1,000,000)
#define TIME_TO_SLEEP_SEC 1800
#define uS_TO_S_FACTOR    1000000ULL

// Chân nút bấm đánh thức khẩn cấp (Phải là chân thuộc RTC GPIO: GPIO 0, 2, 4, 12-15, 25-27, 32-39)
#define WAKEUP_PIN GPIO_NUM_33

// Biến lưu trữ trong bộ nhớ RTC Fast Memory (Không bị xóa khi chip ngủ sâu)
RTC_DATA_ATTR int bootCount = 0;

void setup() {
    Serial.begin(115200);
    bootCount++;
    Serial.printf("ESP32 thuc giac! Lan khoi dong thu: %d\n", bootCount);

    // 1. Đọc nhanh cảm biến nhiệt độ / điện áp pin
    float batteryVoltage = analogRead(34) * (3.3f / 4095.0f) * 2.0f; // Mạch phân áp 1:1
    Serial.printf("Dien ap pin: %.2fV\n", batteryVoltage);

    // 2. Cấu hình nguồn đánh thức: Theo Timer RTC (Định kỳ 30 phút thức 1 lần)
    esp_sleep_enable_timer_wakeup(TIME_TO_SLEEP_SEC * uS_TO_S_FACTOR);

    // 3. Cấu hình nguồn đánh thức: Theo chân nút bấm (Mức LOW khi nhấn nút)
    esp_sleep_enable_ext0_wakeup(WAKEUP_PIN, 0);

    Serial.println("Chuan bi vao che do Deep Sleep tiet kiem pin...");
    Serial.flush(); // Đợi xuất hết dữ liệu Serial trước khi ngắt nguồn CPU

    // 4. Bat dau ngu sau
    esp_deep_sleep_start();
}

void loop() {
    // Vòng lặp này không bao giờ chạy tới vì chip đã ngủ trong hàm setup()
}
```

---

## 3. Quy Tắc Kỹ Thuật Khi Dùng Deep Sleep
1. **Lưu dữ liệu tạm:** Mọi biến toàn cục thông thường sẽ bị xóa sạch khi ngủ. Nếu muốn lưu số đo hoặc bộ đếm qua các lần ngủ, bắt buộc phải dùng từ khóa `RTC_DATA_ATTR`.
2. **Chọn đúng chân RTC GPIO:** Không phải chân GPIO nào cũng đánh thức được chip khi ngủ sâu. Chỉ những chân gắn với khối nguồn RTC (như GPIO 32, 33, 34, 35) mới có chức năng `EXT0 Wakeup`.
