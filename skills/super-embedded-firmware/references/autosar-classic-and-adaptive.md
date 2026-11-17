# Kiến Trúc Phần Mềm Ô Tô Chuẩn AUTOSAR (Classic & Adaptive Platform)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nắm vững cấu trúc phân tầng tiêu chuẩn công nghiệp ô tô toàn cầu AUTOSAR *(AUTomotive Open System ARchitecture)* được áp dụng tại VinFast, Bosch và các hãng sản xuất xe hơi hàng đầu.

---

## 1. Tại Sao Ngành Ô Tô Lại Cần Chuẩn AUTOSAR? (Theo Feynman)

- **Trước khi có AUTOSAR:** Mỗi hãng xe viết phần mềm theo kiểu "may đo thủ công" gắn chặt vào chip của từng nhà sản xuất vi điều khiển (NXP, Infineon, Renesas). Khi chip bị hết hàng hoặc đổi nhà cung cấp $\rightarrow$ Phải đập đi viết lại toàn bộ phần mềm từ đầu, tốn hàng chục triệu đô la!
- **Giải pháp AUTOSAR:** Giống như **hệ điều hành Windows trên máy tính**:
  - Không cần biết máy tính dùng chip Intel hay AMD hay card màn hình rời nào.
  - Phần mềm ứng dụng (ví dụ: Thuật toán túi khí, điều khiển phanh) được viết độc lập ở tầng trên cùng.
  - Khi đổi chip phần cứng $\rightarrow$ Chỉ cần thay driver tầng đáy *(MCAL)*, 90% phần mềm phía trên giữ nguyên vẹn 100%!

---

## 2. Mô Hình 4 Tầng Của AUTOSAR Classic Platform

```text
┌────────────────────────────────────────────────────────┐
│ 1. Tầng Ứng Dụng (Application Layer - SWC)             │
│    Các thành phần phần mềm nghiệp vụ (Đèn, Gạt nước)   │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 2. Môi Trường Thực Thi (Runtime Environment - RTE)     │
│    "Hệ thần kinh trung ương": Định tuyến tin nhắn giữa │
│    các SWC mà không cần biết chúng nằm ở đâu           │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 3. Phần Mềm Cơ Sở (Basic Software - BSW)               │
│    Dịch vụ hệ thống, Quản lý bộ nhớ NVRAM, CAN/LIN     │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 4. Tầng Trừu Tượng Vi Điều Khiển (MCAL)                │
│    Driver phần cứng trực tiếp thanh ghi: ADC, PWM, DIO │
└────────────────────────────────────────────────────────┘
```

---

## 3. So Sánh AUTOSAR Classic vs. AUTOSAR Adaptive (Xe Tự Hành & AI)
| Tiêu chí | AUTOSAR Classic (CP) | AUTOSAR Adaptive (AP) |
| :--- | :--- | :--- |
| **Phần cứng mục tiêu** | Vi điều khiển 16/32-bit (ARM Cortex-M, TriCore) | Bộ xử lý đa nhân 64-bit (ARM Cortex-A, NVIDIA Orin) |
| **Hệ điều hành** | OSEK / Real-time OS tĩnh | POSIX OS (Linux nhúng, QNX Neutrino) |
| **Giao tiếp liên kết** | CAN, LIN, FlexRay theo tín hiệu cố định | Automotive Ethernet, SOME/IP, DDS hướng dịch vụ |
| **Nhiệm vụ trên xe** | Phanh ABS, Túi khí, Động cơ (An toàn cứng ASIL-D) | Hệ thống tự hành ADAS, Màn hình Infotainment, AI Vision |
