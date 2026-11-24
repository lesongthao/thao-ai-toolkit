# Cẩm Nang Kiểm Chứng Hình Thức & Mô Hình Hóa TLA+

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Kiểm chứng hình thức (Formal Verification):** Sử dụng các phương pháp toán học nghiêm ngặt để chứng minh rằng một hệ thống phần mềm hoặc giao thức phần cứng luôn chạy đúng trong 100% mọi tình huống có thể xảy ra.
- **Ẩn dụ đời sống:** Kiểm thử thông thường (Unit Test) giống như thả 100 con chuột vào một mê cung để xem chúng có tìm được đường ra không; Kiểm chứng hình thức giống như việc chứng minh bằng hình học rằng trong mê cung không hề tồn tại bất kỳ ngõ cụt nào.
- **Ngôn ngữ TLA+ (Temporal Logic of Actions):** Do tiến sĩ Leslie Lamport (giải thưởng Turing) sáng tạo, dùng để mô hình hóa các trạng thái và biến cố trong hệ thống phân tán phức tạp.

## 2. Hai Đặc Tính Toán Học Bắt Buộc Trong TLA+
1. **Đặc tính an toàn (Safety Property):** Đảm bảo rằng *những điều tồi tệ sẽ không bao giờ xảy ra* (ví dụ: hai chiếc xe không bao giờ cùng đi vào một làn đường đơn tại cùng một thời điểm).
2. **Đặc tính sống (Liveness Property):** Đảm bảo rằng *những điều tốt đẹp cuối cùng rồi cũng sẽ xảy ra* (ví dụ: mọi xe chờ ở cổng bãi đỗ cuối cùng rồi cũng sẽ được mở barie vào trong).

## 3. Mẫu Mô Hình Hóa Thuật Toán Khóa Barie An Toàn Bằng TLA+
```tla
---------------------------- MODULE BarrierLock ----------------------------
EXTENDS Integers, Sequences

VARIABLES barrier_state, sensor_triggered

TypeOK == 
    /\ barrier_state \in {"CLOSED", "OPENING", "OPEN", "CLOSING"}
    /\ sensor_triggered \in {TRUE, FALSE}

Init == 
    /\ barrier_state = "CLOSED"
    /\ sensor_triggered = FALSE

VehicleArrives == 
    /\ barrier_state = "CLOSED"
    /\ sensor_triggered' = TRUE
    /\ barrier_state' = "OPENING"

SafetyInvariant == 
    \* Cảnh báo an toàn: Barie không bao giờ được đóng khi cảm biến phát hiện xe đang đỗ dưới cần gạt
    (sensor_triggered = TRUE) => (barrier_state /= "CLOSING")
=============================================================================
```

## 4. Tiêu Chuẩn Ứng Dụng Trong Hệ Thống An Toàn Sinh Mạng
- Bắt buộc kiểm chứng hình thức cho các giao thức điều khiển phanh khẩn cấp, lái tự động ADAS và chẩn đoán an toàn pin xe điện VinFast.
- Dùng công cụ TLC Model Checker để vét cạn toàn bộ không gian trạng thái, phát hiện các lỗi tranh chấp tài nguyên (Deadlock / Race Conditions) tiềm ẩn.
