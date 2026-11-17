# Cẩm Nang Lập Trình Nhúng An Toàn Bộ Nhớ Bằng Embedded Rust

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Embedded Rust (`no_std`):** Ngôn ngữ lập trình hệ thống hiện đại mang lại hiệu năng cao tương đương C/C++ nhưng triệt tiêu hoàn toàn các lỗi chí mạng như tràn bộ đệm (Buffer Overflow), con trỏ lơ lửng (Dangling Pointer) và tranh chấp dữ liệu (Data Race) ngay tại thời điểm biên dịch.
- **Ẩn dụ đời sống:** Lập trình C giống như lái xe máy không đội mũ bảo hiểm: rất nhẹ và nhanh nhưng ngã một cái là chấn thương sọ não (lỗi bộ nhớ); Rust giống như bộ khung bảo vệ bọc thép: trình biên dịch (Borrow Checker) bắt bạn thắt dây an toàn trước khi nổ máy, không cho phép bạn làm điều dại dột.
- **Chế độ `no_std`:** Vận hành trực tiếp trên kim loại trần (Bare-metal) của chip vi điều khiển ARM Cortex-M hoặc ESP32 mà không cần hệ điều hành và không cần thư viện tiêu chuẩn.

## 2. Ba Nguyên Tắc Quyền Sở Hữu (Ownership & Borrowing)
1. Mỗi vùng nhớ chỉ có duy nhất một chủ sở hữu (Owner) tại một thời điểm.
2. Cho phép nhiều người mượn để đọc (`&T`), nhưng chỉ cho phép duy nhất một người mượn để sửa (`&mut T`).
3. Khi chủ sở hữu ra khỏi phạm vi (Scope), vùng nhớ tự động được giải phóng mà không cần bộ thu gom rác (No Garbage Collector).

## 3. Mẫu Code Nháy Đèn LED An Toàn Trên ARM Cortex-M (Rust)
```rust
#![no_std]
#![no_main]

use panic_halt as _;
use cortex_m_rt::entry;
use stm32f4xx_hal::{pac, prelude::*};

#[entry]
fn main() -> ! {
    // Chiếm quyền sở hữu an toàn các ngoại vi của chip
    let dp = pac::Peripherals::take().unwrap();
    let rcc = dp.RCC.constrain();
    let clocks = rcc.cfgr.sysclk(84.MHz()).freeze();

    // Cấu hình chân GPIOA Pin 5 làm ngõ ra điều khiển rơ-le
    let gpioa = dp.GPIOA.split();
    let mut relay_pin = gpioa.pa5.into_push_pull_output();

    loop {
        relay_pin.set_high();
        cortex_m::asm::delay(84_000_000); // Trì hoãn 1 giây
        relay_pin.set_low();
        cortex_m::asm::delay(84_000_000);
    }
}
```

## 4. Tiêu Chuẩn Chuyển Dịch Công Nghệ
- Không bao giờ sử dụng khối lệnh `unsafe` trừ khi thực sự cần thao tác trực tiếp với các thanh ghi phần cứng được map vào bộ nhớ (Memory-mapped Registers).
- Tận dụng hệ sinh thái thư viện truy cập ngoại vi (Peripheral Access Crates - PAC) chuẩn hóa cho từng dòng vi điều khiển.\n