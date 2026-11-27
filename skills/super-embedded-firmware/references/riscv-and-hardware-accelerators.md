# Cẩm Nang Kiến Trúc RISC-V & Tăng Tốc Phần Cứng AI

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Kiến trúc tập lệnh RISC-V (Open Standard ISA):** Kiến trúc vi xử lý nguồn mở hoàn toàn, không phải trả phí bản quyền như ARM hay x86. Cho phép tùy biến tự do các tập lệnh mở rộng theo nhu cầu riêng.
- **Ẩn dụ đời sống:** ARM giống như một căn biệt thự xây sẵn tiện nghi nhưng bạn không được đập tường sửa chữa; RISC-V giống như bản thiết kế mở: bạn tự do xây thêm một căn phòng bí mật (bộ tăng tốc AI) gắn thẳng vào phòng khách của ngôi nhà.
- **Tập lệnh véc-tơ mở rộng (RISC-V Vector Extension - RVV):** Cung cấp các lệnh xử lý dữ liệu song song (SIMD) trên các thanh ghi véc-tơ độ dài thay đổi (VLEN), tăng tốc gấp 10-20 lần các phép toán tích vô hướng ma trận trong AI.

## 2. Cấu Trúc Khối Đồng Xử Lý Tăng Tốc (NPU Coprocessor on FPGA)
```text
[Lõi vi xử lý RISC-V RV32IMFD]
              │
    (Giao diện mở rộng tùy biến / RoCC Interface)
              │
              ▼
[Bộ đồng xử lý NPU Accelerators (Mảng Systolic Array trên FPGA)]
    ├──> Bộ đệm dữ liệu trọng số (Weight SRAM Buffer)
    ├──> Hàng trăm khối nhân cộng tích lũy (MAC Units INT8)
    └──> Bộ chuyển đổi hàm kích hoạt phần cứng (Activation LUT)
```

## 3. Mẫu Lệnh Hợp Ngữ RISC-V RVV Nhúng Trong C/C++
```c
#include <riscv_vector.h>

void vector_matrix_multiply_int8(const int8_t* a, const int8_t* b, int32_t* c, size_t n) {
    size_t vl;
    for (; n > 0; n -= vl, a += vl, b += vl, c += vl) {
        // Cấu hình độ dài véc-tơ động theo phần cứng hỗ trợ
        vl = __riscv_vsetvl_e8m1(n);
        vint8m1_t va = __riscv_vle8_v_i8m1(a, vl);
        vint8m1_t vb = __riscv_vle8_v_i8m1(b, vl);
        vint32m4_t vc = __riscv_vwmacc_vv_i32m4(__riscv_vmv_v_x_i32m4(0, vl), va, vb, vl);
        __riscv_vse32_v_i32m4(c, vc, vl);
    }
}
```

## 4. Tiêu Chuẩn Thực Chiến Thiết Kế Chip & FPGA
- Tận dụng chuẩn giao tiếp AXI4-Stream để luân chuyển dữ liệu giữa bộ nhớ DDR và mảng tính toán NPU mà không làm nghẽn CPU.
- Luôn kiểm chứng mô hình phần cứng bằng ngôn ngữ Chisel hoặc SystemVerilog trước khi nạp bitstream lên chip FPGA Xilinx Zynq.
