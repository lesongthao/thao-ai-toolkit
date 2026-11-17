# Điều Khiển Vòng Kín PID (Anti-Windup), Xung PWM Phần Cứng & Động Cơ Robotics

> Mức kiểm chứng: tài liệu tham khảo kỹ thuật điều khiển số; luôn giới hạn dòng và thử nghiệm không tải trước khi gắn cơ cấu chấp hành công suất lớn.

## 1. Ba Cạm Bẫy Khi Lập Trình Bộ Điều Khiển PID Trên Vi Điều Khiển
1. **Bão hòa khâu tích phân (*Integral Windup*):** Khi cơ cấu chấp hành đã chạm trần `100% PWM` (hoặc bị kẹt cơ khí), sai số vẫn cộng dồn vào khâu `I`, khiến hệ thống vọt lố dữ dội ngay khi thoát kẹt. Bắt buộc kẹp trần `integral` (Clamping Anti-Windup).
2. **Gai đạo hàm (*Derivative Kick*):** Khi giá trị đặt `setpoint` thay đổi đột ngột, đạo hàm $\frac{de}{dt}$ tăng vọt. Giải pháp chuẩn là tính đạo hàm trên **giá trị đo thực tế (`-d(measurement)/dt`)** kết hợp lọc thông thấp bậc một.
3. **Chu kỳ lấy mẫu trôi dạt (`dt` jitter):** Không đặt PID trong `loop()` tự do; bắt buộc gọi từ tác vụ FreeRTOS định thời chính xác bằng `vTaskDelayUntil`.

## 2. Mã Mẫu C++: Bộ Điều Khiển PID Rời Rạc Chuẩn Công Nghiệp (Cấp Phát Tĩnh)

```cpp
#include <stdint.h>

struct PidController {
    float kp;
    float ki;
    float kd;
    float out_min;
    float out_max;
    float d_alpha;       // Hệ số lọc thông thấp khâu D (0.1 -> 0.3)
    float integral;
    float prev_measured;
    float d_filtered;
    bool initialized;

    void reset() {
        integral = 0.0f;
        prev_measured = 0.0f;
        d_filtered = 0.0f;
        initialized = false;
    }

    float update(float setpoint, float measured, float dt_sec) {
        if (dt_sec <= 0.0001f) return 0.0f;
        const float error = setpoint - measured;

        // Khâu P
        const float p_term = kp * error;

        // Khâu I kèm chống bão hòa (Clamping Anti-Windup)
        integral += ki * error * dt_sec;
        if (integral > out_max) integral = out_max;
        if (integral < out_min) integral = out_min;

        // Khâu D tính trên tín hiệu đo (tránh Derivative Kick) kèm lọc nhiễu
        float raw_d = 0.0f;
        if (initialized) {
            raw_d = -kd * (measured - prev_measured) / dt_sec;
        } else {
            initialized = true;
        }
        prev_measured = measured;
        d_filtered = d_alpha * raw_d + (1.0f - d_alpha) * d_filtered;

        float output = p_term + integral + d_filtered;
        if (output > out_max) output = out_max;
        if (output < out_min) output = out_min;
        return output;
    }
};
```

## 3. Quy Tắc Phát Xung PWM Phần Cứng Trên ESP32 (`LEDC` & `MCPWM`)
- **Điều khiển Servo RC (`50 Hz`):** Chu kỳ $20\,\text{ms}$, độ rộng xung $1.0\,\text{ms} \rightarrow 2.0\,\text{ms}$; dùng độ phân giải `14-bit` trên ngoại vi `LEDC` để bước góc mịn, không rung cơ.
- **Cầu H & Nghịch lưu 3 pha BLDC/FOC (`16 kHz – 25 kHz`):** Đặt tần số PWM trên ngưỡng nghe của tai người ($> 18\,\text{kHz}$) và bắt buộc cấu hình **thời gian chết (`Dead-Time` $200\,\text{ns} - 500\,\text{ns}$)** trên khối `MCPWM` để ngăn hiện tượng trùng dẫn (*shoot-through*) gây nổ MOSFET nửa cầu trên và dưới.

## 4. Nguồn Tham Khảo Chính Thức
- ESP32 MCPWM Peripheral Documentation: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/mcpwm.html
