---
name: thao-qa
description: "Thiết kế và chạy kiểm tra hành vi, kiểm tra tiền bàn giao (giới hạn 300 dòng, type hints, lệch mã băm CRLF/LF đa nền tảng, rò rỉ khóa bí mật) trước khi mở PR hoặc bàn giao."
---

# Xác minh kết quả thật

1. Chọn kiểm tra theo tác động thay đổi và yêu cầu dự án; không tạo test chỉ để lặp lại cấu trúc triển khai.
2. Dùng interpreter và lệnh của dự án. Ghi chính xác lệnh, mã thoát, số test và phạm vi.
3. API: kiểm trạng thái, dữ liệu, quyền và lưu trữ liên quan. UI: kiểm hành vi người dùng nhìn thấy.
4. Với Playwright, ưu tiên locator theo role/label và assertion tự chờ. Không dùng sleep cố định hoặc networkidle làm điều kiện chung cho dashboard WebSocket.
5. Trước khi commit hoặc mở PR trên Windows lên CI Linux, chạy `scripts/preflight_check.py` để rà soát giới hạn 300 dòng/tệp, chú thích kiểu dữ liệu, lệch byte `CRLF/LF` so với Git HEAD và rò rỉ `.env`/token.
6. Phân biệt kiểm tra cấu trúc, unit test, test tích hợp và kiểm tra live; việc một loại đạt không thay thế loại khác.

Chỉ báo đã kiểm tra phần có bằng chứng tương ứng. Đọc [bảng nghiệm thu](references/evidence.md) để chuẩn bị bàn giao.
