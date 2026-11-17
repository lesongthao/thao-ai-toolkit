# Đánh giá và nâng cấp diện rộng 0.2.0
Theo yêu cầu chủ sở hữu, cải tiến cho học tập, công việc, nhiều người dùng và phối hợp CLI.

## Đã thay đổi
- Thống nhất README, PRD, ARCHITECTURE, AGENTS và GEMINI về phiên bản/phạm vi.
- Lõi 6 skill, 8 nhóm gói; giữ đủ 27 skill và 125 references.
- Hồ sơ learn/work và ví dụ thiết bị riêng, không đưa email/mã học viên vào lõi.
- Loại bỏ hướng dẫn tự điền số liệu thật, tự reset/clean và benchmark chưa đo.
- Ingest xem trước, chặn thoát thư mục/ghi đè, kiểm SKILL trước khi ghi.
- Sync chọn gói, khóa một lượt, phục hồi lỗi ghi bắt được.
- Audit kiểm code-span reference, gói, hồ sơ và chỉ mục.
- Workflow có hợp đồng task, khóa, checks, diff, scope và review JSON, giới hạn 1–3 vòng.
- Sửa ví dụ chấm điểm trùng từ; camera ghi rõ chưa tích hợp YOLO/đo latency.
- MCP mặc định tắt; sửa lệnh có tài liệu, đánh dấu mục chưa xác minh.
- Thêm CI offline và ví dụ nghiệm thu độc lập.

## Việc dùng tiếp
Đọc [USER_GUIDE](USER_GUIDE.md), chọn gói và chạy preview trước.
Đọc [VALIDATION](VALIDATION.md) để biết phạm vi đã thử; không xem references là thư viện code được chứng nhận.
Không cần bổ sung skill để dùng nhiều tính năng hơn nếu công cụ/thiết bị chưa có.
Bước sau có giá trị: chạy một task nhỏ trên backend thật rồi ghi bài học/giới hạn cụ thể.
