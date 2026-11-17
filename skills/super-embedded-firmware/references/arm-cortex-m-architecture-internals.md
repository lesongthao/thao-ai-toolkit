# Kiến Trúc Vi Xử Lý ARM Cortex-M: NVIC, HardFault & Thanh Ghi Hệ Thống

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Đi sâu vào tầng phần cứng kiến trúc vi xử lý ARM Cortex-M4/M7 (phổ biến trên các dòng chip ô tô STM32, NXP S32K): Quản trị bộ điều khiển ngắt lồng nhau NVIC, giải mã nguyên nhân gây sập nguồn *(HardFault)* và tối ưu hóa bộ nhớ đệm Cache/TCM.

---

## 1. Bản Chất Bộ Điều Khiển Ngắt Lồng Nhau (NVIC - Nested Vectored Interrupt Controller)

- **Ngắt lồng nhau *(Nested Interrupts)* là gì?**
  - Giả sử CPU đang xử lý ngắt đọc cổng nối tiếp UART (Ưu tiên thấp: Mức 3).
  - Đột nhiên cảm biến va chạm túi khí phát tín hiệu ngắt phần cứng (Ưu tiên sống còn: Mức 0).
  - Khối phần cứng NVIC lập tức "đóng băng" tác vụ UART, đẩy các thanh ghi vào con trỏ ngăn xếp *(Stack Pointer)* trong vòng **12 chu kỳ xung nhịp**, nhảy thẳng vào hàm xử lý nổ túi khí ngay lập tức!
- **Kỹ thuật Tail-Chaining:** Khi xử lý xong ngắt cấp cao, nếu còn ngắt cấp thấp đang chờ $\rightarrow$ NVIC không tốn thời gian phục hồi lại ngăn xếp rồi lại cất đi, mà nó nhảy thẳng sang ngắt tiếp theo chỉ trong 6 chu kỳ $\rightarrow$ Tối ưu thời gian phản hồi cực đại!

---

## 2. Mã Mẫu C: Bắt Vết Và Giải Mã Lỗi Treo Chip (HardFault Handler)

Khi vi điều khiển thực hiện một lệnh cấm (truy cập con trỏ rác `NULL`, chia cho số $0$, hoặc nhảy vào vùng nhớ không hợp lệ), nó nhảy vào hàm ngắt `HardFault_Handler`:

```c
#include <stdint.h>
#include <stdio.h>

// Hàm phân tích các thanh ghi được đẩy vào Stack khi xảy ra sự cố HardFault
void prvGetRegistersFromStack(uint32_t *pulFaultStackAddress) {
    volatile uint32_t r0  = pulFaultStackAddress[0];
    volatile uint32_t r1  = pulFaultStackAddress[1];
    volatile uint32_t r2  = pulFaultStackAddress[2];
    volatile uint32_t r3  = pulFaultStackAddress[3];
    volatile uint32_t r12 = pulFaultStackAddress[4];
    volatile uint32_t lr  = pulFaultStackAddress[5]; // Link Register (Hàm gọi trước đó)
    volatile uint32_t pc  = pulFaultStackAddress[6]; // Program Counter (DÒNG LỆNH GÂY LỖI SẬP MÁY!)
    volatile uint32_t psr = pulFaultStackAddress[7];

    printf("\n=== CHẨN ĐOÁN SẬP NGUỒN HARDFAULT ===\n");
    printf("Địa chỉ lệnh gây lỗi (PC): 0x%08X\n", (unsigned int)pc);
    printf("Hàm gọi trước đó (LR):     0x%08X\n", (unsigned int)lr);

    // Kỹ sư dùng tệp .map biên dịch để đối chiếu địa chỉ PC tìm đúng dòng code C bị hỏng!
    while (1); // Dừng hệ thống an toàn
}
```

---

## 3. Quản Trị Bộ Nhớ TCM (Tightly-Coupled Memory) Cho Bài Toán Thời Gian Thực
Trên các dòng vi xử lý ARM Cortex-M7 (như STM32H7 trên xe hơi):
- **Bộ nhớ ITCM *(Instruction TCM)* & DTCM *(Data TCM)*:** Được kết nối trực tiếp với nhân CPU bằng bus riêng biệt với độ trễ bằng **0 chu kỳ chờ (Zero Wait State)**.
- Mọi mảng dữ liệu tính toán điều khiển phanh động cơ hoặc bộ lọc Kalman bắt buộc phải được đặt vào vùng DTCM để đảm bảo thời gian thực tuyệt đối!
