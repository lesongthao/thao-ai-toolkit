# Hướng Dẫn Kết Nối MQTT & Đọc Cảm Biến Trên ESP32 Chuẩn Mực

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Truyền dữ liệu cảm biến từ ESP32 lên MQTT Broker (ThingsBoard, EMQX, HiveMQ) ổn định, tự phục hồi khi mất WiFi và lọc nhiễu cảm biến bằng thuật toán trung vị (Median Filter).

---

## 1. Kiến Trúc Kết Nối Đàn Hồi (Resilient MQTT Loop)

Thiết bị không được treo đơ (freeze) khi mất kết nối WiFi. Thay vào đó, nó tiếp tục đọc cảm biến và thử kết nối lại theo khoảng thời gian giãn cách (Backoff):

```cpp
#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASS";
const char* mqtt_server = "broker.hivemq.com"; // Hoặc địa chỉ IP ThingsBoard nội bộ
const int mqtt_port = 1883;

WiFiClient espClient;
PubSubClient client(espClient);

unsigned long lastMqttRetry = 0;
const unsigned long MQTT_RETRY_INTERVAL_MS = 5000; // Thử lại sau mỗi 5 giây

void reconnectMQTT() {
    if (WiFi.status() != WL_CONNECTED) {
        return; // Chưa có WiFi thì không thử kết nối MQTT để tránh nghẽn
    }
    
    unsigned long now = millis();
    if (!client.connected() && (now - lastMqttRetry > MQTT_RETRY_INTERVAL_MS)) {
        lastMqttRetry = now;
        Serial.print("Dang thu ket noi MQTT...");
        String clientId = "ESP32_Thao_" + String(random(0xffff), HEX);
        
        if (client.connect(clientId.c_str())) {
            Serial.println(" -> Da ket noi MQTT thanh cong!");
            client.subscribe("v1/devices/me/rpc/request/+"); // Đăng ký nhận lệnh
        } else {
            Serial.printf(" -> That bai, ma loi: %d\n", client.state());
        }
    }
}
```

---

## 2. Lọc Nhiễu Cảm Biến Bằng Bộ Lọc Trung Vị (Median Filter)

Cảm biến analog thường xuyên bị xung gai (Spikes) do nhiễu điện từ. Bộ lọc trung vị loại bỏ 100% các giá trị đột biến:

```cpp
// Lấy 5 mẫu, sắp xếp và chọn giá trị ở giữa
int readMedianSensor(int pin) {
    const int NUM_SAMPLES = 5;
    int samples[NUM_SAMPLES];
    
    for (int i = 0; i < NUM_SAMPLES; i++) {
        samples[i] = analogRead(pin);
        delayMicroseconds(200);
    }
    
    // Sắp xếp nổi bọt đơn giản (Bubble Sort cho 5 phần tử cực nhanh)
    for (int i = 0; i < NUM_SAMPLES - 1; i++) {
        for (int j = i + 1; j < NUM_SAMPLES; j++) {
            if (samples[i] > samples[j]) {
                int temp = samples[i];
                samples[i] = samples[j];
                samples[j] = temp;
            }
        }
    }
    return samples[NUM_SAMPLES / 2]; // Giá trị trung vị loại bỏ hoàn toàn số đo ảo
}
```

---

## 3. Đóng Gói Telemetry JSON & Gửi Đi

```cpp
void sendTelemetry(float temp, float humidity) {
    if (!client.connected()) return;
    
    char payload[128];
    snprintf(payload, sizeof(payload), 
             "{\"temperature\":%.2f,\"humidity\":%.2f,\"status\":\"online\"}", 
             temp, humidity);
             
    client.publish("v1/devices/me/telemetry", payload);
    Serial.printf("Da gui goi tin telemetry: %s\n", payload);
}
```
