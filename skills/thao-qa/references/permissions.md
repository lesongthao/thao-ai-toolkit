# Mẫu bảng quyền và kiểm chứng

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

Lập bảng resource x action x role: xem camera, đọc ảnh cảnh báo, xác nhận, phê duyệt escalation, thay luật, xem nhật ký.
Các quyền cụ thể phải được chốt theo yêu cầu; không tự suy ra mọi quản lý đều được làm mọi việc.
Tách actor do server xác thực khỏi dữ liệu người dùng gửi.
Viết test thiếu đăng nhập, sai role, truy cập ID khác và thao tác lặp cho các đường quan trọng.

Với HITL (con người xác nhận), xác định trạng thái trước/sau, ai có quyền, xử lý phê duyệt trùng và dữ liệu bằng chứng.
Video giả lập không đại diện cho mức bảo vệ của một hệ thống camera thật.

Nguồn: [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [Codex sandbox and approvals](https://learn.chatgpt.com/docs/agent-approvals-security).
