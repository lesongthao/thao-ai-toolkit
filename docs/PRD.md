# Đặc tả — Thao AI Toolkit 0.1.0

## Người dùng và mục tiêu
Người mới lập trình, dùng Windows 11, Python 3.12+, VS Code, Codex CLI và Antigravity CLI.
Tạo bộ nền tảng nhỏ có nguồn, đồng bộ có kiểm soát, và bàn giao công việc giữa hai agent.

## Phạm vi bản đầu
1. Tám skill tiếng Việt: đặc tả, debug, FastAPI, UI web, QA, bảo mật, bàn giao, nghiên cứu nguồn.
2. References riêng cho mỗi skill, dẫn nguồn chính thức; một ví dụ MIT upstream đặt ở vendor/, không tự kích hoạt.
3. Công cụ audit, kiểm tra CLI, sync mặc định dry-run và kiểm tra bằng unittest.
4. Công cụ trao đổi CLI theo lượt, có preview, timeout, tệp yêu cầu/kết quả và cơ chế phát hiện lỗi.
5. Hướng dẫn thao tác cho người mới, giấy phép và nguồn rõ ràng.

## Tiêu chí nghiệm thu
- Đủ SKILL.md có name/description và references tồn tại; không có liên kết nội bộ bị mất.
- Sync chạy lại không thay đổi ngoài dự kiến, không ghi đè skill không thuộc bộ và từ chối bản đã bị sửa tại đích.
- Audit, sync và test chạy offline bằng standard library, không yêu cầu API key.
- Doctor chỉ tìm CLI và gọi --version. Các lượt agent_exchange --execute cần backend của nhà cung cấp; preview không gọi model.
- Không sửa AGENTS.md, cấu hình, plugin hoặc skill toàn máy đã có.
- Mỗi lần gọi CLI có trạng thái thật; auth/network/timeout/permission denial được báo rõ, không coi là review thành công.
- Agent không tự quyết định triển khai công khai, nâng quyền toàn máy hay chi tiền ngoài lượt CLI được yêu cầu.

## Giới hạn
Không tuyên bố đạt production, tối ưu token, được chứng nhận hoặc thay thế kiến thức lập trình.
Không có Kubernetes, huấn luyện GPU, 32 agent, dịch vụ MCP hay đồng bộ toàn máy tự bật.
CLI cần đăng nhập riêng; tài khoản có hạn mức riêng. Bản đầu triển khai một công việc nhỏ theo lượt.
