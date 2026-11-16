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
| **Thiết kế mạch in PCB Altium & KiCad** | `references/pcb-design-kicad-altium-rules.md` | Quy chuẩn PCB 4-6 lớp, kiểm soát trở kháng 50/90 ohm, phân tầng Ground Plane |
| **Chống nhiễu điện từ EMI/EMC Ô tô** | `references/emc-emi-high-speed-routing.md` | Chuẩn CISPR 25, vòng lặp dòng hồi tiếp Return Path, bảo vệ phóng tĩnh điện TVS ESD |
| **Thiết kế khối nguồn SMPS Buck & LDO** | `references/power-management-smps-ldo.md` | Hạ áp 12V xe hơi hiệu suất 92%, kết hợp LDO siêu sạch nuôi cảm biến ADC |
| **Kiến trúc phần mềm ô tô AUTOSAR** | `references/autosar-classic-and-adaptive.md` | Mô hình 4 tầng Classic MCAL/RTE/BSW/SWC và Adaptive Platform trên nền Linux |
| **Mạng Automotive Ethernet & SOME/IP** | `references/automotive-ethernet-and-someip.md` | Chuẩn 100BASE-T1 1 cặp dây xoắn đôi, kiến trúc dịch vụ SOME/IP, đồng bộ TSN |
| **Chẩn đoán lỗi ô tô UDS & OBD-II** | `references/uds-diagnostic-protocol-iso14229.md` | Giao thức ISO 14229 qua cổng OBD-II, đọc mã lỗi DTC, freeze frame và nạp lại ECU |
| **Kiến trúc vi xử lý ARM Cortex-M** | `references/arm-cortex-m-architecture-internals.md` | Khối ngắt NVIC, hàm bắt vết sập nguồn HardFault Handler, bộ nhớ thời gian thực TCM |
| **Lập trình nhúng Linux & Kernel Driver** | `references/embedded-linux-kernel-and-device-drivers.md` | Cây thiết bị Device Tree (.dts), viết module nhân Linux (.ko), character device driver |
| **Kiến trúc tập lệnh RISC-V & Tăng tốc AI** | `references/riscv-and-hardware-accelerators.md` | Tập lệnh véc-tơ RVV, thiết kế bộ đồng xử lý NPU Systolic Array trên chip FPGA |
| **Hệ điều hành công nghiệp Zephyr RTOS** | `references/zephyr-rtos-industrial-architecture.md` | Device Tree, Kconfig, lập lịch đa nhiệm tiền định, hàng đợi IPC, meta-tool west |
| **Bảo mật phần cứng & Khởi động an toàn** | `references/hardware-security-secure-boot-trustzone.md` | Root of Trust, ARM TrustZone-M, sinh số PUF, mã hóa Flash chống trích xuất |
| **Toàn vẹn tín hiệu mạch in cao tần (SI)** | `references/high-speed-pcb-signal-integrity.md` | Đường truyền vi sai 90/100 ohm USB3/PCIe, phân tích S-parameters, khử crosstalk |
| **Mạng phân phối nguồn PDN & Tản nhiệt** | `references/power-delivery-network-and-thermal.md` | Trở kháng mục tiêu Target Impedance, tầng tụ giải ghép, ma trận lỗ tản nhiệt Thermal Vias |
| **Quản lý pin ô tô điện VinFast BMS** | `references/bms-battery-management-system.md` | Giám sát pack pin cao áp 400V/800V, thuật toán Coulomb Counting đo SoC/SoH, cân bằng cell |
| **Lập trình phần cứng số FPGA Verilog** | `references/fpga-verilog-digital-design.md` | Thiết kế mạch số chạy song song phần cứng, máy trạng thái FSM, đếm xung encoder động cơ |
| **Lập trình nhúng an toàn Embedded Rust** | `references/embedded-rust-no-std-safety.md` | Ngôn ngữ Rust bare-metal no_std, Ownership & Borrowing triệt tiêu rò rỉ bộ nhớ ARM/ESP32 |
| **Mạng ô tô tốc độ cao CAN XL & FlexRay** | `references/automotive-can-xl-and-flexray.md` | Chuẩn CAN XL 20 Mbps payload 2048 bytes, FlexRay song kênh cho lái điện tử Steer-by-Wire |
| **Xử lý tín hiệu âm thanh & DSP rung động** | `references/audio-dsp-fft-vibration-nvh.md` | Biến đổi FFT nhanh, ảnh phổ Mel-Spectrogram, phân tích rung lắc động cơ chẩn đoán hỏng hóc |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Embedded Invariants)

1. **Tuyệt đối cấm cấp phát động tự do (`malloc`/`new`) trong vòng lặp chính:** Mọi buffer cho mạng, cảm biến hoặc màn hình phải được cấp phát tĩnh (Static Allocation) tại thời điểm khởi động để chống phân mảnh RAM.
2. **Hàm xử lý ngắt (ISR) phải chạy trong nano-giây:** Không bao giờ gọi hàm `printf`, `delay`, hay ghi Flash trong ISR. Chỉ set cờ (Flag) hoặc đẩy dữ liệu vào FreeRTOS Queue (`FromISR`).
3. **Luôn bật Watchdog Timer (WDT):** Mọi tác vụ dài hạn bắt buộc phải reset watchdog định kỳ để tự khởi động lại khi chip bị treo do sốc điện hoặc nhiễu điện từ (EMI).
