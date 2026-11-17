# FreeRTOS Task Synchronization & Memory Safety Architecture

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Nguyên Tắc Phân Quyền & Ưu Tiên Task (Task Priorities)
Trong hệ thống nhúng đa nhiệm (FreeRTOS trên ESP32/STM32):
* **Task khẩn cấp (Priority High: 5 - 10):** Đọc cảm biến ngắt, giải mã gói tin truyền thông (UART/CAN). Phải xử lý cực nhanh rồi nhường CPU (`vTaskDelay(1)` hoặc chờ Queue).
* **Task nghiệp vụ (Priority Medium: 2 - 4):** Xử lý thuật toán lọc dữ liệu, điều khiển cơ cấu chấp hành (Relay, PWM, Motor).
* **Task truyền thông & Hiển thị (Priority Low: 1):** Gửi MQTT lên đám mây, vẽ màn hình LCD/OLED, ghi log thẻ nhớ SD.

## 2. Giao Tiếp An Toàn Giữa Các Task Bằng Queue
Tuyệt đối không dùng biến toàn cục (Global Variables) không đồng bộ để truyền dữ liệu giữa các task.

```c
// Ví dụ mẫu FreeRTOS Queue chuẩn mực:
typedef struct {
    uint32_t timestamp;
    float temperature;
    float humidity;
    uint8_t error_code;
} sensor_payload_t;

QueueHandle_t xSensorQueue = NULL;

void vSensorTask(void *pvParameters) {
    sensor_payload_t data;
    for (;;) {
        // Đọc cảm biến
        data.timestamp = xTaskGetTickCount();
        data.temperature = read_temp_sensor();
        data.humidity = read_humidity_sensor();
        data.error_code = 0;

        // Đẩy vào Queue (chờ tối đa 10 ticks nếu queue đầy)
        if (xQueueSend(xSensorQueue, &data, (TickType_t)10) != pdPASS) {
            // Queue đầy: Ghi nhận cảnh báo tràn hàng đợi
        }
        vTaskDelay(pdMS_TO_TICKS(100)); // Chu kỳ 100ms
    }
}
```

## 3. Khóa Bảo Vệ Tài Nguyên Chung Bằng Mutex
Khi nhiều task cùng truy cập một bus I2C hoặc cổng UART:
* Luôn dùng `SemaphoreHandle_t` kiểu Mutex.
* Có thời gian chờ (Timeout), không bao giờ dùng `portMAX_DELAY` để tránh treo toàn bộ hệ thống nếu phần cứng bị kẹt bus.
