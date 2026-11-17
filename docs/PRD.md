# Đặc tả 0.2.0
Người dùng: người học và kỹ sư dùng Python 3.12+, ưu tiên Windows. Không yêu cầu dùng mọi gói.

## Phạm vi
- Lõi và gói web/AI/thị giác/nhúng/học tập/tự động hóa/cá nhân tùy chọn.
- Hồ sơ learn/work, không trộn thông tin người sở hữu vào quy tắc chung.
- Nạp tài liệu xem trước, chặn traversal/ghi đè/symlink; không tự tải/xác minh nguồn.
- Sync theo gói, manifest, khóa ghi, khôi phục lỗi ghi bắt được; không prune.
- Workflow có task JSON: plan → implement → verify → review, tối đa 1–3 vòng.
- Audit đường dẫn tham khảo, schema danh mục, Python và giới hạn dòng.

## Input/output
- ingest_reference(root, skill, nội dung, apply) → đường dẫn dự kiến/đã ghi, ValueError khi không hợp lệ.
- sync(root, target, apply, selected) → actions/manifest; dừng khi bản đích đã sửa.
- agent_exchange(task, context, profile) → preview hoặc phản hồi, verified=false.
- workflow(task JSON đáng tin) → state/result; DONE chỉ khi có artifacts, checks đạt và review chấp thuận.

## Nghiệm thu
Hồi quy traversal, trùng tên, thiếu SKILL, reference hỏng, phủ định nội dung.
Model lỗi, checks fail, không có artifact, vượt phạm vi đều không DONE.
Không tự reset, phát hành, sửa cấu hình toàn máy. Tối đa 300 dòng/tệp Python.
Phân biệt kiểm thử mô phỏng với backend thật và phần cứng thật.
Giới hạn thời gian/vòng không phải trần chi phí cứng; chưa xác minh mọi reference.

## Mặc định toàn AI_Workspace

- Một toolkit dùng chung, mỗi dự án có task Markdown/JSON và kiểm thử riêng.
- Codex `gpt-6.1-sol` high lập kế hoạch/review; Antigravity
  `gemini-3.8-flash-high` high triển khai, khai báo tại `agent-defaults.json`.
- `check_cwd` tùy chọn cho kiểm thử trong thư mục con; mặc định gốc dự án.
- Quy tắc Codex toàn cục chỉ bật quy trình này dưới AI_Workspace; hướng dẫn
  riêng của dự án được tôn trọng, không chép quy tắc Lab 9 sang mọi dự án.
- CLI chuẩn bị hợp đồng trước, không chạy task chưa được kiểm tra; các lời
  gọi bên trong có cờ môi trường chống khởi động workflow lồng nhau.
- Cài đặt có bản sao lưu và kiểm tra file nguồn không thay đổi trước khi ghi.
- Nghiệm thu: hồi quy toolkit qua, audit qua, sync dry-run qua; kiểm tra model
  của hai project độc lập và một tác vụ sửa file thật ở dự án thử nghiệm.
