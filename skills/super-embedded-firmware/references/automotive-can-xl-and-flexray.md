# Cẩm Nang Mạng Ô Tô Tốc Độ Cao: CAN FD, CAN XL (CiA 610 / ISO 11898-1:2024) & FlexRay

> Mức kiểm chứng: tài liệu tham khảo dựa trên đặc tả ISO 11898-1:2024 và CiA 610; kiểm tra bộ điều khiển phần cứng của MCU mục tiêu trước khi thiết kế.

## 1. Bảng Đối Chiếu Ba Thế Hệ Mạng CAN & FlexRay Trong Kiến Trúc Xe Điện

| Đặc tính kỹ thuật | Classic CAN (2.0B) | CAN FD | CAN XL (ISO 11898-1:2024) | FlexRay |
| :--- | :--- | :--- | :--- | :--- |
| **Tốc độ pha dữ liệu** | Tối đa $1\,\text{Mbps}$ | $2\text{–}8\,\text{Mbps}$ | **$10\text{–}20\,\text{Mbps}$** (với bộ thu phát SIC XL) | $10\,\text{Mbps}$ / kênh (kép) |
| **Tải dữ liệu (Payload)** | $0\text{–}8\,\text{bytes}$ | $0\text{–}64\,\text{bytes}$ | **$1\text{–}2048\,\text{bytes}$** (bọc trọn khung Ethernet) | $0\text{–}254\,\text{bytes}$ |
| **Trường định danh / Ưu tiên** | 11-bit hoặc 29-bit ID | 11-bit hoặc 29-bit ID | **11-bit Priority ID + 32-bit Acceptance Field** | TDMA theo khe thời gian tĩnh |
| **Độ tin cậy kiểm lỗi CRC** | 15-bit CRC | 17-bit / 21-bit CRC | **13-bit Preface CRC + 32-bit Frame CRC** | 24-bit Header/Frame CRC |
| **Ứng dụng điển hình** | Thân vỏ, cụm công tắc, BMS phụ | Cảm biến ADAS, nạp firmware ECU | Liên kết Zonal ECU, đường hầm IP/SOME-IP | Hệ thống lái/phanh điện tử |

## 2. Cấu Trúc Khung CAN XL & Trường `SDT` (Service Data Unit Type)

CAN XL tách hoàn toàn chức năng **trọng tài ưu tiên đường truyền (`11-bit Priority ID`)** khỏi **định danh nội dung dữ liệu (`32-bit Acceptance Field` + `8-bit SDT` + `8-bit Virtual CAN Network ID`)**, cho phép đóng gói trực tiếp khung Ethernet IEEE 802.3 trên hai dây xoắn đôi chi phí thấp.

## 3. Quản Trị Lỗi Đường Bus & Khôi Phục Trạng Thái `Bus-Off` An Toàn

Khi có nhiễu nặng hoặc chập dây, bộ đếm lỗi phát `TEC` (*Transmit Error Counter*) vượt `255` sẽ đẩy bộ điều khiển CAN vào trạng thái **`Bus-Off`** (ngắt khỏi mạng để không làm tê liệt các ECU khác). Không bao giờ khôi phục tức thì liên tục trong vòng lặp kín gây bão khung lỗi; phải áp dụng khôi phục có trễ tăng dần (*Exponential Backoff*):

```c
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint8_t attempt;
    uint32_t next_retry_ms;
} CanBusOffRecovery;

uint32_t schedule_bus_off_recovery(CanBusOffRecovery* ctx, uint32_t now_ms) {
    // Chờ tối thiểu 100ms ở lần đầu (128x11 bit lặng bus), sau đó nhân đôi tối đa 2000ms
    const uint32_t base_delays_ms[] = {100U, 200U, 500U, 1000U, 2000U};
    uint8_t idx = ctx->attempt < 4U ? ctx->attempt : 4U;
    ctx->attempt++;
    ctx->next_retry_ms = now_ms + base_delays_ms[idx];
    return ctx->next_retry_ms;
}
```

## 4. Nguồn Tham Khảo Chính Thức
- CAN in Automation (CiA) CAN XL Specifications Overview: https://www.can-cia.org/can-knowledge/can-xl
