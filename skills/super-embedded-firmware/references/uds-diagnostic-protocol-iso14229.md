# Giao Thức Chẩn Đoán Lỗi Ô Tô UDS (ISO 14229-1) & Tầng Vận Chuyển ISO-TP (ISO 15765-2)

> Mức kiểm chứng: tài liệu tham khảo dựa trên chuẩn ISO 14229-1 và ISO 15765-2; tuyệt đối không gửi dịch vụ ghi/xóa (`0x2E`, `0x31`, `0x34`) lên xe thương mại khi chưa có tài liệu ma trận CAN của nhà sản xuất.

## 1. Cấu Trúc Bản Tin UDS & Quy Tắc Phản Hồi Tích Cực / Tiêu Cực

- **Phản hồi tích cực (*Positive Response*):** Byte đầu tiên của tải UDS bằng **`SID + 0x40`** (ví dụ gửi `0x22 F1 90` đọc số khung VIN $\rightarrow$ ECU trả lời `0x62 F1 90 <17 bytes VIN>`).
- **Phản hồi từ chối (*Negative Response*):** Có cấu trúc 3 bytes **`0x7F <SID_gốc> <NRC>`**, trong đó `NRC` (*Negative Response Code*) chỉ rõ nguyên nhân:
  - `0x11` (`serviceNotSupported`), `0x13` (`incorrectMessageLengthOrInvalidFormat`), `0x22` (`conditionsNotCorrect` — ví dụ xe đang lăn bánh nên cấm nạp lại ECU), `0x33` (`securityAccessDenied`), `0x78` (`responsePending` — ECU xin gia hạn thời gian chờ `P2*`).

| SID | Tên dịch vụ chuẩn ISO 14229 | Ứng dụng thực tế trong chẩn đoán & sản xuất |
| :---: | :--- | :--- |
| `0x10` | `DiagnosticSessionControl` | Chuyển phiên `0x01` Default, `0x02` Programming (Bootloader), `0x03` Extended |
| `0x11` | `ECUReset` | Khởi động lại cứng (`0x01`) hoặc mềm (`0x03`) sau khi cập nhật cấu hình |
| `0x14` / `0x19` | `ClearDTC` / `ReadDTCInformation` | Đọc mã lỗi 3-byte DTC kèm mặt nạ trạng thái (`0x19 02 AF`) và xóa lỗi lưu trữ |
| `0x22` / `0x2E` | `Read/WriteDataByIdentifier` | Đọc thông số thời gian thực (SoC pin, nhiệt độ cell, VIN `0xF190`) theo DID 16-bit |
| `0x27` | `SecurityAccess` | Xin `Seed` lẻ (`0x27 01`) và gửi `Key` chẵn (`0x27 02`) mở khóa vùng nhạy cảm |
| `0x34` / `0x36` / `0x37` | `RequestDownload` / `TransferData` | Nạp phân vùng firmware mới qua cổng chẩn đoán CAN/DoIP |
| `0x3E` | `TesterPresent` | Gói nhịp tim `0x3E 00` mỗi `2000 ms` giữ phiên mở rộng không bị tự thoát về Default |

## 2. Phân Mảnh Gói Tin Dài Bằng ISO-TP (ISO 15765-2 Trên Khung CAN 8 Bytes)

- **Single Frame (`SF`, nibble cao `0x0`):** Tải $\le 7\,\text{bytes}$, ví dụ `[0x03, 0x22, 0xF1, 0x90, 0xAA, 0xAA, 0xAA, 0xAA]`.
- **First Frame (`FF`, nibble cao `0x1`):** Tải $> 7\,\text{bytes}$, 12 bit đầu chỉ tổng độ dài tải (tối đa 4095 bytes), kèm 6 bytes dữ liệu đầu tiên.
- **Flow Control (`FC`, nibble cao `0x3`):** Máy thu gửi ngược lại chỉ định `BlockSize` và thời gian nghỉ tối thiểu `STmin` trước khi máy phát đẩy chuỗi **Consecutive Frames (`CF`, `0x21..0x2F`)**.

```c
#include <stdint.h>
#include <stdbool.h>

// Đóng gói khung đơn UDS ReadDataByIdentifier (0x22) trên CAN 8-byte có đệm 0xAA
void build_uds_read_did_sf(uint16_t did, uint8_t can_payload[8]) {
    can_payload[0] = 0x03U;                     // ISO-TP Single Frame, độ dài 3 bytes
    can_payload[1] = 0x22U;                     // SID: ReadDataByIdentifier
    can_payload[2] = (uint8_t)(did >> 8U);      // DID MSB
    can_payload[3] = (uint8_t)(did & 0xFFU);    // DID LSB
    for (int i = 4; i < 8; i++) {
        can_payload[i] = 0xAAU;                 // Đệm chuẩn tránh độ dài khung biến thiên
    }
}
```

## 3. Nguồn Tham Khảo Chính Thức
- Linux Kernel SocketCAN ISO-TP (`can-isotp`) Documentation: https://docs.kernel.org/networking/iso15765-2.html
