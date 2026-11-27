# Cẩm Nang Lập Trình Phần Cứng Số FPGA Verilog

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Mảng cổng lập trình được dạng trường (Field Programmable Gate Array - FPGA):** Chip bán dẫn chứa hàng triệu cổng logic (Logic Gates), bảng tra cứu (LUT), và khối nhớ (BRAM) cho phép kỹ sư tự "chế tạo mạch điện tử phần cứng" hoàn toàn bằng code.
- **Ẩn dụ đời sống:** Vi điều khiển giống như một người công nhân đọc từng dòng chỉ thị bằng mắt rồi làm việc (tuần tự); FPGA giống như bạn tự tay xây dựng một hệ thống ống dẫn cơ học: nước đổ vào đầu này là tự động chảy ra đầu kia ngay lập tức ở tốc độ ánh sáng (song song tuyệt đối).
- **Ngôn ngữ mô tả phần cứng (Hardware Description Language - Verilog):** Khác biệt hoàn toàn với C hay Python: các câu lệnh chạy song song đồng thời cùng lúc trên phần cứng vật lý tại mỗi sườn xung nhịp Clock.

## 2. Kiến Trúc Khối Đếm Xung Tần Số Cao & Máy Trạng Thái (FSM)
```text
[Xung nhịp Clock 100MHz] ──> [Thanh ghi Flip-Flop] ──> [Mạng Logic Tổ Hợp]
                                       │ (Đồng bộ nhịp)
                                       ▼
                       [Cổng xuất tín hiệu điều khiển Barie]
```

## 3. Mẫu Module Verilog Đếm Xung Encoder Động Cơ Xe
```verilog
module motor_quadrature_encoder (
    input  wire clk,          // Xung nhịp hệ thống 50MHz
    input  wire reset_n,      // Tín hiệu reset mức thấp
    input  wire phase_a,      // Tín hiệu kênh A từ encoder quang học
    input  wire phase_b,      // Tín hiệu kênh B
    output reg  [31:0] count  // Bộ đếm vị trí góc quay 32-bit
);

    reg [1:0] a_delayed, b_delayed;

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            count <= 32'd0;
            a_delayed <= 2'b00;
            b_delayed <= 2'b00;
        end else begin
            a_delayed <= {a_delayed[0], phase_a};
            b_delayed <= {b_delayed[0], phase_b};

            // Phát hiện sườn xung kênh A để xác định chiều quay tiến/lùi
            if (a_delayed[1] ^ a_delayed[0]) begin
                if (phase_a ^ phase_b)
                    count <= count + 1'b1; // Quay theo chiều kim đồng hồ
                else
                    count <= count - 1'b1; // Quay ngược chiều kim đồng hồ
            end
        end
    end

endmodule
```

## 4. Tiêu Chuẩn Thực Chiến Thiết Kế Chip
- Luôn kiểm soát hiện tượng bấp bênh trạng thái (Metastability) bằng cách cho tín hiệu bất đồng bộ từ bên ngoài đi qua 2 tầng thanh ghi Flip-Flop đồng bộ (2-Stage Synchronizer).
- Chạy kiểm tra phân tích thời gian tĩnh (Static Timing Analysis - STA) để đảm bảo không bị vi phạm thời gian thiết lập (Setup Time) và thời gian giữ (Hold Time).\n
