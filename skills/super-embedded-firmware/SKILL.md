---
name: super-embedded-firmware
description: Cẩm nang kỹ thuật hệ thống nhúng, lập trình vi điều khiển cấp sản xuất (ESP32, STM32, ARM Cortex-M) bằng C/C++, FreeRTOS, PlatformIO. Quản trị bộ nhớ nghiêm ngặt, ngắt cứng và tối ưu năng lượng.
---

# ⚡ Super Skill: Embedded Firmware Engineering (v2.0)

> **Mục tiêu:** Xây dựng firmware vi điều khiển ổn định 24/7, không rò rỉ bộ nhớ (Zero Memory Leak), không nghẽn ngắt, kiểm soát chặt chẽ tài nguyên RAM/Flash trên chip.

---

## 📑 Bảng Định Tuyến References Chuyên Sâu (Nạp On-Demand)

| Vấn đề Kỹ Thuật | Tài liệu Reference Nạp Vào | Nội dung cốt lõi |
| :--- | :--- | :--- |
| **Phần cứng bàn làm việc ESP32 & Arduino** | `references/esp32-arduino-hardware-specs.md` | Ghép nối ESP32-WROOM và Arduino Uno, mức áp 3.3V/5V, chân strapping, ADC1 WiFi safe |
| **Đồng bộ hóa tác vụ & Tránh Deadlock** | `references/freertos-task-synchronization.md` | Queue, Semaphore, Mutex, tránh Priority Inversion, Stack size allocation |
| **Giao thức mạng ô tô CAN Bus 2.0B** | `references/can-bus-and-automotive-protocols.md` | Bộ thu phát TWAI trên ESP32 đọc dữ liệu xe điện VinFast, trở đầu cuối 120 ohm |
| **Lọc nhiễu cảm biến Kalman 1D & DSP** | `references/sensor-filtering-kalman-dsp.md` | Bộ lọc Kalman 1 chiều siêu nhẹ khử nhiễu dao động cho góc nghiêng IMU, cảm biến |
| **Tiết kiệm pin & Ngủ sâu Deep Sleep** | `references/low-power-deep-sleep-esp32.md` | Chế độ ngủ sâu dưới 10uA, đánh thức định kỳ bằng RTC Timer và ngắt nút bấm GPIO |
| **Truyền thông UART & Bộ đệm vòng Ringbuffer** | `references/uart-dma-ringbuffer-protocols.md` | Triển khai Circular Buffer không đánh rơi byte khi nhận dữ liệu tốc độ cao baud 115200 |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Embedded Invariants)

1. **Tuyệt đối cấm cấp phát động tự do (`malloc`/`new`) trong vòng lặp chính:** Mọi buffer cho mạng, cảm biến hoặc màn hình phải được cấp phát tĩnh (Static Allocation) tại thời điểm khởi động để chống phân mảnh RAM.
2. **Hàm xử lý ngắt (ISR) phải chạy trong nano-giây:** Không bao giờ gọi hàm `printf`, `delay`, hay ghi Flash trong ISR. Chỉ set cờ (Flag) hoặc đẩy dữ liệu vào FreeRTOS Queue (`FromISR`).
3. **Luôn bật Watchdog Timer (WDT):** Mọi tác vụ dài hạn bắt buộc phải reset watchdog định kỳ để tự khởi động lại khi chip bị treo do sốc điện hoặc nhiễu điện từ (EMI).
