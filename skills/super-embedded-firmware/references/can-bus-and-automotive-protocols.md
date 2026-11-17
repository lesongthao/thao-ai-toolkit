# Giao Thức Mạng Ô Tô CAN Bus 2.0B & Ứng Dụng Đọc Dữ Liệu Xe VinFast Trên ESP32

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nắm vững cấu trúc mạng truyền thông tiêu chuẩn trên xe hơi (CAN Bus - Controller Area Network), kết nối vi điều khiển ESP32 với bộ thu phát vi sai để đọc dữ liệu vận tốc, vòng tua máy và tình trạng pin xe điện.

---

## 1. Bản Chất Mạng CAN Bus Trên Xe Hơi (Theo Feynman)

- **Tại sao trên xe hơi không dùng dây điện thông thường?** Một chiếc ô tô hiện đại có hàng chục hộp điều khiển *(ECU - Electronic Control Unit)*: phanh ABS, túi khí, động cơ điện, điều hòa, cửa xe. Nếu nối dây trực tiếp giữa từng hộp với nhau, xe sẽ cần hàng kilomet dây đồng nặng hàng trăm cân!
- **Giải pháp Feynman:** Mạng CAN Bus giống như **một cuộc họp có 2 đường dây mic chung (CAN High và CAN Low)**:
  - Mọi hộp điều khiển đều nối chung vào 2 sợi dây xoắn đôi này.
  - Khi hộp pin muốn thông báo: *"Pin còn 85%"*, nó phát gói tin lên đường dây. Tất cả các hộp khác (màn hình đồng hồ, điều hòa) đều nghe thấy và tự quyết định xem có cần xử lý hay không.
  - **Khử nhiễu vi sai *(Differential Signaling)*:** 2 dây có điện áp ngược pha nhau. Khi xe đi qua khu vực sóng radio mạnh hoặc sấm sét, nhiễu tác động đều lên cả 2 dây $\rightarrow$ Bộ thu chỉ lấy hiệu số $(V_{CANH} - V_{CANL})$ nên khử sạch 100% tiếng ồn điện từ!

---

## 2. Mã Mẫu C++ (ESP32): Nhận Dữ Liệu Khung Tin CAN Bus Qua Bộ Thu Phát TWAI

ESP32 tích hợp sẵn bộ điều khiển CAN phần cứng gọi là **TWAI *(Two-Wire Automotive Interface)***, chỉ cần gắn thêm IC thu phát (Transceiver) SN65HVD230 (3.3V):

```cpp
#include <Arduino.h>
#include "driver/twai.h"

// Định nghĩa chân nối với CAN Transceiver (SN65HVD230)
#define CAN_TX_PIN GPIO_NUM_5
#define CAN_RX_PIN GPIO_NUM_4

void setupCAN() {
    // 1. Cấu hình tốc độ chuẩn 500kbps (Tốc độ phổ biến của hệ thống truyền động ô tô)
    twai_general_config_t g_config = TWAI_GENERAL_CONFIG_DEFAULT(CAN_TX_PIN, CAN_RX_PIN, TWAI_MODE_NORMAL);
    twai_timing_config_t t_config = TWAI_TIMING_CONFIG_500KBITS();
    twai_filter_config_t f_config = TWAI_FILTER_CONFIG_ACCEPT_ALL(); // Nhận toàn bộ gói tin

    // 2. Khởi tạo và khởi động driver phần cứng
    if (twai_driver_install(&g_config, &t_config, &f_config) == ESP_OK) {
        Serial.println("TWAI (CAN Driver) cai dat thanh cong!");
    }
    twai_start();
}

void loop() {
    twai_message_t message;
    // Chờ nhận gói tin CAN trong tối đa 50ms
    if (twai_receive(&message, pdMS_TO_TICKS(50)) == ESP_OK) {
        Serial.printf("ID Nhan: 0x%03X | Do dai (DLC): %d | Data: ", message.identifier, message.data_length_code);
        for (int i = 0; i < message.data_length_code; i++) {
            Serial.printf("%02X ", message.data[i]);
        }
        Serial.println();
    }
}
```

---

## 3. Quy Tắc Sống Còn Khi Ghép Nối Mạng CAN
1. **Trở đầu cuối $120\Omega$ (Termination Resistors):** Hai đầu xa nhất của đường bus bắt buộc phải có 2 điện trở $120\Omega$ nối giữa CAN_H và CAN_L để triệt tiêu sóng phản xạ. Không có trở này mạng sẽ bị nghẽn gói tin lập tức.
2. **Điện áp logic an toàn:** Dùng transceiver hỗ trợ mức 3.3V (như SN65HVD230 hoặc VP230) khi nối ESP32. Nếu dùng MCP2515 cấp nguồn 5V thì chân RX của ESP32 phải có cầu phân áp trở!
