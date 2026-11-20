---
name: thao-qa
description: "Thiết kế và chạy kiểm tra hành vi, kiểm tra tiền bàn giao (giới hạn 300 dòng, type hints, lệch mã băm CRLF/LF đa nền tảng, rò rỉ khóa bí mật, chồng lấn HUD Playwright & xác minh GitHub Public) trước khi mở PR hoặc bàn giao."
---

# Xác minh kết quả thật

1. Chọn kiểm tra theo tác động thay đổi và yêu cầu dự án; không tạo test chỉ để lặp lại cấu trúc triển khai.
2. Dùng interpreter và lệnh của dự án. Ghi chính xác lệnh, mã thoát, số test và phạm vi.
3. API: kiểm trạng thái, dữ liệu, quyền và lưu trữ liên quan. UI: kiểm hành vi người dùng nhìn thấy ở cả `1280×720` và `1280×640`, kiểm tra va chạm khung hình chữ nhật (*Bounding-Box Overlap* = 0) và tự bật/tắt preview server trong script kiểm thử để chạy 1 lệnh ăn ngay.
4. Với Playwright, ưu tiên locator theo role/label và assertion tự chờ; khi chụp ảnh hoặc đổi trạng thái tab/HUD, xem lại ảnh chụp thật để phát hiện chồng lấn hoặc lỗi tương phản.
5. Trước khi commit, gắn tag hoặc nộp bài, chạy `scripts/preflight_check.py` để rà soát giới hạn 300 dòng/tệp (Python & TypeScript), chú thích kiểu dữ liệu, lệch byte `CRLF/LF` so với Git HEAD, kích thước media (`< 100 MB`), tệp rác trong `docs/` và rò rỉ `.env`/token.
6. Khi bàn giao qua GitHub công khai, kiểm tra trực tiếp bằng REST API không đăng nhập (`public: true`, đủ tags, Release `v1.0.0` có Assets thật, CI Actions `success`, đường dẫn demo HTTP `200`).
7. Phân biệt kiểm tra cấu trúc, unit test, test tích hợp và kiểm tra live; việc một loại đạt không thay thế loại khác.

Chỉ báo đã kiểm tra phần có bằng chứng tương ứng. Đọc [bảng nghiệm thu](references/evidence.md) để chuẩn bị bàn giao.
