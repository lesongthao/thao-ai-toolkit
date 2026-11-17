# Lọc Nhiễu Tín Hiệu Cảm Biến Bằng Bộ Lọc Kalman 1D & Moving Average

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Xử lý tín hiệu cảm biến rung lắc, dao động điện áp hoặc cảm biến khoảng cách siêu âm bị nhảy số ảo bằng các thuật toán xử lý tín hiệu số DSP *(Digital Signal Processing)* nhẹ nhàng chạy được trên vi điều khiển.

---

## 1. Bản Chất Của Bộ Lọc Kalman (Theo Feynman)

- **Vấn đề thực tế:** Cảm biến đo khoảng cách siêu âm hoặc cảm biến góc nghiêng xe hơi lúc nào cũng bị "nhiễu" do tiếng ồn cơ khí hoặc dao động mặt đường.
- **Giải pháp Feynman:** Bộ lọc Kalman giống như một **người hoa tiêu lái thuyền thông minh**:
  - Người hoa tiêu có 2 nguồn thông tin:
    1. *Dự đoán lý thuyết:* Vừa nãy thuyền đi tốc độ này, thì bây giờ chắc nó ở khoảng vị trí này.
    2. *Số đo la bàn thực tế:* La bàn rung lắc báo vị trí kia.
  - Người hoa tiêu **không tin mù quáng vào bên nào**: Anh ta dung hòa giữa *Dự đoán* và *Số đo thực tế* dựa trên độ tin cậy của cảm biến để tìm ra vị trí thật sát nhất!

---

## 2. Mã Mẫu C++: Bộ Lọc Kalman 1 Chiều (1D Kalman Filter) Cực Nhẹ

Thuật toán chỉ tốn vài phép tính cộng trừ nhân chia số thực, chạy mượt mà trên cả Arduino Uno và ESP32:

```cpp
#include <Arduino.h>

class SimpleKalmanFilter {
private:
    float _err_measure; // Sai số đo lường của cảm biến (R)
    float _err_estimate; // Sai số ước lượng của hệ thống (P)
    float _q;            // Nhiễu quá trình biến đổi (Q)
    float _current_estimate; // Giá trị ước lượng tốt nhất hiện tại
    float _last_estimate;
    float _kalman_gain;  // Hệ số khuếch đại Kalman (K)

public:
    SimpleKalmanFilter(float mea_e, float est_e, float q) {
        _err_measure = mea_e;
        _err_estimate = est_e;
        _q = q;
        _current_estimate = 0.0f;
        _last_estimate = 0.0f;
    }

    float updateEstimate(float measurement) {
        // Bước 1: Tính toán hệ số khuếch đại Kalman
        _kalman_gain = _err_estimate / (_err_estimate + _err_measure);

        // Bước 2: Hiệu chỉnh giá trị ước lượng dựa trên số đo mới
        _current_estimate = _last_estimate + _kalman_gain * (measurement - _last_estimate);

        // Bước 3: Cập nhật sai số ước lượng cho chu kỳ tiếp theo
        _err_estimate = (1.0f - _kalman_gain) * _err_estimate + fabsf(_last_estimate - _current_estimate) * _q;
        _last_estimate = _current_estimate;

        return _current_estimate;
    }
};

// Khởi tạo bộ lọc: Sai số đo = 2.0, Sai số ước lượng ban đầu = 2.0, Nhiễu quá trình = 0.05
SimpleKalmanFilter kalman(2.0f, 2.0f, 0.05f);

void testSensor() {
    float rawValue = analogRead(34) * (3.3f / 4095.0f); // Đọc điện áp thô
    float filteredValue = kalman.updateEstimate(rawValue); // Giá trị sau khi lọc phẳng mịn
    Serial.printf("Raw: %.2fV | Kalman: %.2fV\n", rawValue, filteredValue);
}
```

---

## 3. So Sánh Các Bộ Lọc Cảm Biến Thông Dụng
| Bộ lọc | Ưu điểm | Nhược điểm | Ứng dụng khuyên dùng |
| :--- | :--- | :--- | :--- |
| **Trung vị (Median)** | Khử 100% xung gai đột biến | Chậm 1 vài chu kỳ lấy mẫu | Cảm biến siêu âm, quang trở LDR |
| **Trung bình trượt (Moving Avg)** | Rất dễ lập trình, làm mịn sóng | Bị trễ pha *(Phase Lag)* | Đo nhiệt độ, điện áp pin từ từ |
| **Kalman 1D** | Phản ứng nhanh, lọc mượt mà | Cần tinh chỉnh tham số $Q$ và $R$ | Góc nghiêng IMU, vận tốc xe VinFast |
