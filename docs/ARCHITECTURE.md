# Kiến trúc

## Kho nguồn và skill sử dụng
skills/ là nguồn chuẩn của bộ này. tools/sync_skills.py sao chép toàn bộ từng skill vào đích do người dùng chỉ định.
Một skill tự chứa references của nó để sao chép sang dự án khác không mất đường dẫn.
sources.json và NOTICE.md quản lý nguồn; vendor/ chỉ tham khảo và giữ nguyên giấy phép riêng.

## Luồng điều phối
Người dùng -> tasks/*.md -> Codex lập kế hoạch -> tệp kết quả -> Antigravity thực hiện -> Codex review -> người dùng nghiệm thu.
tools/agent_exchange.py là bộ chuyển tiếp một lượt: đọc prompt, chèn context được chỉ định, gọi CLI, lưu kết quả.
Không có hai agent tự do sửa cùng code, không có vòng lặp vô hạn và không suy ra quyền từ câu trả lời của agent.

## Hợp đồng công cụ
audit.py: đầu vào root; đầu ra báo cáo lỗi cấu trúc và exit code khác 0 nếu không đạt.
sync_skills.py: đầu vào root, target-dir và --apply tùy chọn; đầu ra kế hoạch/manifest SHA-256. Mặc định không ghi.
doctor.py: tìm đường dẫn/version CLI, không kiểm tra nội dung khóa đăng nhập.
agent_exchange.py: đầu vào prompt/context, agent, timeout; đầu ra response.md và result.json trong .runs/.

## Phân quyền và dữ liệu
Đường dẫn context do người dùng chọn phải nằm trong workspace; không nhận .env hoặc tệp auth.
Plan/review dùng read-only hoặc plan. Antigravity triển khai dùng interactive khi cần duyệt; không tự bật bypass.
Phiên CLI vẫn cần quyền của hệ điều hành để ghi dữ liệu ứng dụng và gọi backend. Script không lách sandbox bên ngoài.
Chỉ chứa dữ liệu mẫu giả lập. Tên vai trò lập trình không phải quyền đăng nhập của ứng dụng giám sát an ninh.
