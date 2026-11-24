# Triển Khai Mô Hình AI Lên Vi Điều Khiển ESP32 (TensorFlow Lite Micro)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Chạy trực tiếp mạng nơ-ron nhận diện giọng nói hoặc phân loại rung động cảm biến trên chip vi điều khiển ESP32-S3 với bộ nhớ RAM giới hạn dưới vài trăm Kilobyte.

---

## 1. Bản Chất Của TensorFlow Lite for Microcontrollers (Theo Feynman)

- **AI trên máy tính:** Có hàng chục Gigabyte RAM, thoải mái cấp phát bộ nhớ động (`malloc`).
- **AI trên Vi điều khiển (Microcontroller):** Chỉ có khoảng $300\text{KB} - 512\text{KB}$ SRAM nội bộ. Tuyệt đối không được cấp phát động vì sẽ làm vỡ vụn RAM *(Memory Fragmentation)* và treo chip!
- **Giải pháp Tensor Arena:** Giống như việc **thuê sẵn một bãi đỗ xe cố định $150\text{KB}$ ngay từ khi bật nguồn**. Toàn bộ phép tính nơ-ron chỉ được diễn ra gói gọn trong bãi đỗ xe đó, không được lấn ra ngoài một byte nào!

---

## 2. Mã Mẫu C++: Khởi Tạo Bộ Thông Dịch TFLite Micro Trên ESP32

```cpp
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"

// Mảng byte chứa trọng số mô hình đã xuất từ tệp .tflite sang mảng C const unsigned char
extern const unsigned char g_model_data[];

// Cấp phát tĩnh Tensor Arena 120KB trong vùng nhớ nội bộ
constexpr int kTensorArenaSize = 120 * 1024;
uint8_t tensor_arena[kTensorArenaSize];

void setupTFLite() {
    // 1. Ánh xạ dữ liệu mô hình
    const tflite::Model* model = tflite::GetModel(g_model_data);

    // 2. Nạp bộ giải quyết các toán tử (Ops Resolver)
    static tflite::AllOpsResolver resolver;

    // 3. Khởi tạo bộ thông dịch vi mô
    static tflite::MicroInterpreter static_interpreter(
        model, resolver, tensor_arena, kTensorArenaSize);

    // 4. Phân bổ bộ nhớ các lớp nơ-ron trong Tensor Arena
    TfLiteStatus allocate_status = static_interpreter.AllocateTensors();
    if (allocate_status != kTfLiteOk) {
        Serial.println("Loi: Tensor Arena khong du dung luong!");
        return;
    }

    Serial.println("TFLite Micro khoi tao thanh cong tren ESP32!");
}
```

---

## 3. Quy Tắc Bất Biến Khi Chạy AI Trên Vi Điều Khiển
1. **Kiểm tra dung lượng Tensor Arena:** Luôn đo lượng RAM thực tế sử dụng qua `interpreter->arena_used_bytes()`. Đảm bảo lượng RAM còn dư cho vi điều khiển ít nhất $40\text{KB}$ để chạy stack WiFi và FreeRTOS.
2. **Khai thác phần cứng SIMD:** Trên ESP32-S3, kích hoạt cờ biên dịch `ESP-NN` để tăng tốc độ nhân ma trận bằng tập lệnh xử lý vector của lõi Xtensa LX7.
