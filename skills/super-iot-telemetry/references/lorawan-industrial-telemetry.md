# Cẩm Nang Giao Thức Mạng Tầm Xa LoRaWAN Công Nghiệp

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Mạng diện rộng tầm xa (Long Range Wide Area Network - LoRaWAN):** Công nghệ truyền dữ liệu không dây công suất cực thấp, cho phép cảm biến gửi dữ liệu đi xa 10 - 15 km mà chỉ cần một viên pin con thỏ chạy suốt 5 năm.
- **Ẩn dụ đời sống:** Giống như một chiếc còi cứu hộ phát ra âm thanh tần số đặc biệt: dù gió thổi ầm ầm (nhiễu môi trường lớn), người ở trạm gác cách xa hàng cây số vẫn nghe thấy rõ tín hiệu nhờ công nghệ biến điệu trải phổ Chirp Spread Spectrum.
- **Phân loại thiết bị LoRaWAN:**
  - **Class A:** Tiết kiệm pin nhất; thiết bị chỉ mở 2 cửa sổ nhận ngắn ngủi ngay sau khi gửi dữ liệu lên.
  - **Class B:** Mở cửa sổ nhận định kỳ đồng bộ theo tín hiệu hải đăng (Beacon) của trạm phát.
  - **Class C:** Luôn luôn mở bộ thu nhận sóng, dùng cho thiết bị cắm nguồn điện lưới liên tục.

## 2. Quy Trình Xác Thực Kích Hoạt Qua Sóng (OTAA Join Procedure)
```text
[Thiết bị cảm biến (End Device)]                 [Trạm chủ mạng (ChirpStack / TTN)]
              │                                                │
              │ ── 1. Gửi gói tin tham gia (Join Request) ───> │
              │    (Mang DevEUI, AppEUI, sinh DevNonce)        │
              │                                                │ (Xác thực khóa AppKey)
              │ <── 2. Trả gói tin chấp thuận (Join Accept) ── │
              │    (Gửi AppNonce, NetID, DLSettings)           │
              │                                                │
    (Sinh khóa phiên an toàn NwkSKey & AppSKey)
              │
              │ ── 3. Truyền dữ liệu cảm biến đã mã hóa AES ─> │
```

## 3. Mẫu Khởi Tạo Payload Nhị Phân Nén Siêu Nhẹ (C Struct)
```c
#include <stdint.h>

// Ép cấu trúc bộ nhớ sát chặt (Packed) không có khoảng đệm thừa
typedef struct __attribute__((packed)) {
    uint8_t sensor_type;    // 1 byte định danh
    int16_t temperature_x10;// 2 bytes: Nhiệt độ nhân 10 (ví dụ 254 = 25.4 độ C)
    uint16_t humidity_x10;  // 2 bytes: Độ ẩm nhân 10
    uint16_t battery_mv;    // 2 bytes: Điện áp pin (mV)
} LoRaTelemetryPayload;     // Tổng kích thước chỉ đúng 7 bytes!
```

## 4. Tiêu Chuẩn Vận Hành Trạm Thu Phát
- Luôn kích hoạt thuật toán điều chỉnh tốc độ dữ liệu thích ứng (Adaptive Data Rate - ADR) để tối ưu công suất phát sóng dựa trên khoảng cách.
- Tuân thủ quy định chu kỳ chiếm dụng tần số (Duty Cycle < 1%) theo chuẩn viễn thông Việt Nam (băng tần AS923).
