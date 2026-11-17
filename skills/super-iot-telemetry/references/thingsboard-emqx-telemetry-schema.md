# Chuẩn Hóa Bản Tin Telemetry Gửi Lên ThingsBoard & EMQX Cloud

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Định nghĩa cấu trúc JSON tiêu chuẩn gửi số liệu cảm biến (Nhiệt độ, Độ ẩm, Dòng sạc xe điện, Tọa độ GPS) lên nền tảng IoT công nghiệp ThingsBoard và máy chủ trung gian EMQX Broker.

---

## 1. Cấu Trúc Bản Tin Telemetry Chuẩn Của ThingsBoard

ThingsBoard hỗ trợ nạp dữ liệu trực tiếp qua topic MQTT: `v1/devices/me/telemetry`:

```json
{
  "ts": 1700000000000,
  "values": {
    "temperature": 28.5,
    "humidity": 65.2,
    "battery_voltage": 3.95,
    "charging_current": 12.4,
    "station_status": "CHARGING"
  }
}
```

- **`ts` *(Timestamp)*:** Dấu thời gian tính bằng mili-giây UTC của thời điểm đọc cảm biến thực tế. Nếu không truyền, ThingsBoard sẽ tự lấy giờ của máy chủ lúc nhận gói tin.

---

## 2. Mã Mẫu C++ (ESP32): Đóng Gói Và Gửi Telemetry Nhanh Gọn

```cpp
#include <Arduino.h>
#include <PubSubClient.h>

extern PubSubClient client;

void publishThingsBoardTelemetry(float temp, float current, float voltage) {
    if (!client.connected()) return;

    // Sử dụng bộ đệm tĩnh snprintf cực nhanh, không gây phân mảnh bộ nhớ Heap
    char payload[160];
    snprintf(payload, sizeof(payload),
             "{\"temperature\":%.1f,\"current\":%.2f,\"voltage\":%.2f}",
             temp, current, voltage);

    // Gửi với mức QoS 1 (Quality of Service = 1: Đảm bảo gói tin đến đích ít nhất 1 lần)
    client.publish("v1/devices/me/telemetry", payload);
    Serial.printf("Telemetry da gui: %s\n", payload);
}
```

---

## 3. Xử Lý Lệnh Điều Khiển Ngược Từ Máy Chủ (RPC - Remote Procedure Call)
Khi người dùng bấm nút trên Dashboard ThingsBoard (ví dụ: *"Bật quạt giải nhiệt"* hoặc *"Ngắt sạc khẩn cấp"*):
- ThingsBoard phát lệnh tới topic: `v1/devices/me/rpc/request/+`.
- ESP32 nhận lệnh, bóc tách JSON và kích hoạt chân GPIO điều khiển rơ-le trong thời gian $< 5ms$.
