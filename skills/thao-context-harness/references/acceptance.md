# Ví dụ đặc tả: xác nhận cảnh báo

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

Đề xuất để thảo luận, không phải yêu cầu đã chốt của dự án khác.

- Input: alert_id, danh tính đã xác thực, thời điểm máy chủ, khóa idempotency nếu nghiệp vụ cần.
- Output: trạng thái xác nhận, confirmed_by và confirmed_at.
- Quyền: lập bảng hành động cho bảo vệ và quản lý; kiểm ở backend cho từng yêu cầu.
- Lỗi: chưa đăng nhập, sai quyền, không tìm thấy cảnh báo, trạng thái không cho phép.
- Gửi lại cùng thao tác không được tạo nhật ký sai hoặc lặp escalation.
- Lưu và tải lại phải giữ kết quả; kiểm tra restart nếu có lưu trữ.
- Việc xác nhận và phê duyệt escalation là hai chuyển trạng thái khác nhau.

Tiêu chí kiểm tra cần gồm một đường đi hợp lệ và các tình huống sai quyền, dữ liệu thiếu, yêu cầu lặp liên quan.
Lựa chọn ngưỡng, vai trò và giao thức phải được ghi như quyết định của dự án.

Nguồn tham khảo: [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/).
