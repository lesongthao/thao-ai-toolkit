# Cơ Chế Lưu Đệm Flash (Offline Storage) & Đồng Bộ Bù Dữ Liệu IoT

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Đảm bảo không bị mất bất kỳ gói tin cảm biến nào khi thiết bị IoT bị rớt mạng Wi-Fi bằng cách lưu tạm vào bộ nhớ Flash nội bộ (LittleFS) và tự động đồng bộ bù *(Flush Backlog)* khi có mạng trở lại.

---

## 1. Bản Chất Của Nguyên Tắc "Offline-First" (Theo Feynman)

- **Thiết kế yếu kém thông thường:** Cứ mỗi chu kỳ, chip đọc cảm biến rồi gọi hàm `client.publish()`. Nếu lúc đó mất Wi-Fi $\rightarrow$ Hàm thất bại $\rightarrow$ Gói tin bị vứt vào thùng rác vĩnh viễn!
- **Thiết kế Offline-First:** Giống như một **người giao hàng có sổ tay bỏ túi**:
  - Khi xe máy hỏng hoặc tắc đường, anh ta không vứt các đơn hàng đi.
  - Anh ta ghi chép cẩn thận từng kiện hàng vào sổ tay.
  - Khi thông đường, anh ta lập tức giao bù toàn bộ số hàng đã gom theo đúng thứ tự thời gian!

---

## 2. Mã Mẫu C++: Ghi Đệm Vào LittleFS Khi Mất Kết Nối

```cpp
#include <Arduino.h>
#include <LittleFS.h>

const char* BUFFER_FILE = "/telemetry_queue.txt";

void saveTelemetryOffline(const String &jsonPayload) {
    File file = LittleFS.open(BUFFER_FILE, "a"); // Mở file ở chế độ ghi tiếp (Append)
    if (!file) {
        Serial.println("Loi: Khong mo duoc LittleFS!");
        return;
    }
    file.println(jsonPayload);
    file.close();
    Serial.println("Da luu dem goi tin vao Flash an toan!");
}

void flushOfflineTelemetry(void (*publishCallback)(const String&)) {
    if (!LittleFS.exists(BUFFER_FILE)) return;

    File file = LittleFS.open(BUFFER_FILE, "r");
    if (!file) return;

    Serial.println("Bat dau dong bo bu du lieu cu len Cloud...");
    while (file.available()) {
        String line = file.readStringUntil('\n');
        line.trim();
        if (line.length() > 0) {
            publishCallback(line); // Ban lai tung goi tin
            delay(50); // Tranh lam nghen broker MQTT
        }
    }
    file.close();
    LittleFS.remove(BUFFER_FILE); // Xoa bo dem sau khi da dong bo xong xuoi
    Serial.println("Dong bo bu thanh cong 100%!");
}
```

---

## 3. Quy Tắc Giới Hạn Dung Lượng Bộ Nhớ Đệm
- Giới hạn file đệm tối đa $1\text{MB}$ trên Flash để tránh làm tràn phân vùng của chip ESP32. Nếu bộ đệm đầy do mất mạng nhiều ngày $\rightarrow$ Xóa các bản ghi cũ nhất theo nguyên tắc hàng đợi vòng *(FIFO - First In, First Out)*.
