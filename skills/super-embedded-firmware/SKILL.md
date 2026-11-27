---
name: super-embedded-firmware
description: "Kỹ thuật hệ thống nhúng, vi điều khiển & điện tử ô tô: ESP32, STM32, ARM Cortex-M, RISC-V, FreeRTOS, Zephyr, PlatformIO/Unity HIL, PID/PWM/FOC, Modbus RS485, ESP-NOW, CAN/CAN XL/UDS/AUTOSAR, BMS, FPGA, Embedded Rust và thiết kế PCB/EMI."
---

# Kỹ Thuật Hệ Thống Nhúng & Điện Tử Ô Tô (`super-embedded-firmware`)

1. **Kiểm tra an toàn điện áp & chân vi điều khiển trước khi viết mã:**
   - **ESP32-WROOM (`3.3V`):** Tránh treo tải kéo mức lúc nạp/khởi động trên chân *Strapping* (`GPIO 0, 2, 12, 15`), không dùng các chân nối Flash SPI (`GPIO 6–11`), và chỉ đọc analog trên **ADC1 (`GPIO 32–39`)** khi đang bật Wi-Fi/BLE (`ADC2` bị tranh chấp phần cứng).
   - **Arduino Uno (`5.0V`):** Khi giao tiếp UART/SPI với cảm biến hoặc ESP32 `3.3V`, bắt buộc có cầu phân áp hoặc mạch chuyển mức logic hai chiều.
2. **Tách lớp phần cứng (*HAL Separation*):** Cô lập thuật toán điều khiển/lọc nhiễu/đóng gói khung truyền khỏi thanh ghi phần cứng để biên dịch và chạy kiểm thử đơn vị `Unity` ngay trên máy tính khi chưa cắm mạch thật.
3. **Thời gian thực tất định:** Giữ hàm ngắt (*ISR*) siêu ngắn (chỉ đặt cờ hoặc đẩy vào hàng đợi không khóa), ưu tiên bộ đệm tĩnh thay vì cấp phát động phân mảnh trên vòng lặp dài ngày và bật *Watchdog Timer* gắn với tiến trình sống thật.

## Tham khảo theo nhu cầu

- [Kiến Trúc Vi Xử Lý ARM Cortex-M: NVIC, HardFault & Thanh Ghi Hệ Thống](references/arm-cortex-m-architecture-internals.md)
- [Cẩm Nang Xử Lý Tín Hiệu Âm Thanh & Rung Động (Audio DSP & NVH)](references/audio-dsp-fft-vibration-nvh.md)
- [Cẩm Nang Mạng Ô Tô Tốc Độ Cao: CAN FD, CAN XL & FlexRay](references/automotive-can-xl-and-flexray.md)
- [Mạng Ethernet Ô Tô (100BASE-T1) & Giao Thức Dịch Vụ SOME/IP](references/automotive-ethernet-and-someip.md)
- [Kiến Trúc Phần Mềm Ô Tô Chuẩn AUTOSAR (Classic & Adaptive Platform)](references/autosar-classic-and-adaptive.md)
- [Cẩm Nang Hệ Thống Quản Lý Pin Ô Tô Điện (VinFast BMS)](references/bms-battery-management-system.md)
- [Giao Thức Mạng Ô Tô CAN Bus 2.0B & Ứng Dụng Đọc Dữ Liệu Xe VinFast Trên ESP32](references/can-bus-and-automotive-protocols.md)
- [Lập Trình Nhúng Linux: Cây Thiết Bị (Device Tree) & Trình Điều Khiển Thiết Bị (Device Driver)](references/embedded-linux-kernel-and-device-drivers.md)
- [Cẩm Nang Lập Trình Nhúng An Toàn Bộ Nhớ Bằng Embedded Rust](references/embedded-rust-no-std-safety.md)
- [Chống Nhiễu Điện Từ (EMI/EMC) & Bảo Vệ Đường Nguồn Ô Tô (CISPR 25 / ISO 7637-2)](references/emc-emi-high-speed-routing.md)
- [Cẩm Nang Ghép Nối Phần Cứng ESP32 & Arduino Uno Chuẩn Xác](references/esp32-arduino-hardware-specs.md)
- [Cẩm Nang Lập Trình Phần Cứng Số FPGA Verilog](references/fpga-verilog-digital-design.md)
- [FreeRTOS Task Synchronization & Memory Safety Architecture](references/freertos-task-synchronization.md)
- [Cẩm Nang Bảo Mật Phần Cứng & Khởi Động An Toàn (Secure Boot)](references/hardware-security-secure-boot-trustzone.md)
- [Cẩm Nang Toàn Vẹn Tín Hiệu & Mạch In Cao Tần (Signal Integrity)](references/high-speed-pcb-signal-integrity.md)
- [Tiết Kiệm Năng Lượng & Chế Độ Ngủ Sâu (ESP32 Deep Sleep)](references/low-power-deep-sleep-esp32.md)
- [Truyền Thông Công Nghiệp Modbus RTU (RS485) & Kết Nối Nội Bộ ESP-NOW / BLE](references/modbus-rs485-ble-espnow-fieldbus.md)
- [Quy Chuẩn Thiết Kế Mạch In (PCB Design Rules) Trên KiCad & Altium Designer](references/pcb-design-kicad-altium-rules.md)
- [Điều Khiển Vòng Kín PID (Anti-Windup), Xung PWM Phần Cứng & Động Cơ Robotics](references/pid-control-pwm-foc-robotics.md)
- [Biên Dịch Dòng Lệnh & Kiểm Thử Tự Động Firmware (PlatformIO CLI, ESP-IDF v5 & Unity HIL)](references/platformio-espidf-cli-hil-testing.md)
- [Cẩm Nang Mạng Phân Phối Nguồn & Tản Nhiệt (PDN & Thermal Design)](references/power-delivery-network-and-thermal.md)
- [Thiết Kế Khối Nguồn Hạ Áp: Nguồn Xung (SMPS Buck) vs. Nguồn Tuyến Tính (LDO)](references/power-management-smps-ldo.md)
- [Cẩm Nang Kiến Trúc RISC-V & Tăng Tốc Phần Cứng AI](references/riscv-and-hardware-accelerators.md)
- [Lọc Nhiễu Tín Hiệu Cảm Biến Bằng Bộ Lọc Kalman 1D & Moving Average](references/sensor-filtering-kalman-dsp.md)
- [Truyền Thông Nối Tiếp UART Tốc Độ Cao & Bộ Đệm Vòng (Ringbuffer)](references/uart-dma-ringbuffer-protocols.md)
- [Giao Thức Chẩn Đoán Lỗi Ô Tô UDS (ISO 14229-1) & Tầng Vận Chuyển ISO-TP (ISO 15765-2)](references/uds-diagnostic-protocol-iso14229.md)
- [Cẩm Nang Hệ Điều Hành Nhúng Công Nghiệp Zephyr RTOS](references/zephyr-rtos-industrial-architecture.md)
