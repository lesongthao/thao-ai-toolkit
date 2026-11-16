# Bàn giao toolkit

## Trạng thái
Bản 0.1.0 đã có artifacts và trao đổi CLI thật; kết quả chi tiết và giới hạn trong docs/VALIDATION.md.

## Phân công
- Codex hiện tại: đặc tả, skill và references, công cụ nối CLI, tích hợp, kiểm tra.
- Worker Codex tooling: audit, sync, doctor và unit tests độc lập.
- Worker Codex source_review: kiểm chứng nguồn/giấy phép, không sửa cấu hình.
- Antigravity CLI: lượt phản biện độc lập sau khi artifacts đủ để đọc; kết quả giữ trong .runs/ và được tổng hợp vào VALIDATION.md.

## Bàn giao hiện tại
- Tám skill và references đã tạo, đã sync vào .agents/skills của dự án này.
- Công cụ audit/sync/doctor và agent_exchange dùng standard library.
- Nguồn chính thức và một ví dụ MIT upstream được ghi trong sources.json, NOTICE.md và vendor/.
- Hai CLI đã hoàn tất lượt trao đổi ngắn; chi tiết trong docs/AGENT-EXCHANGE-RESULTS.md.
- Bước tiếp theo: dùng một task nhỏ, xác minh artifact và kiểm thử hành vi; chỉ một bên sửa cùng code.

## Quy tắc bàn giao
Mỗi task ghi mục tiêu, đường dẫn được sửa, tiêu chí nghiệm thu, lệnh kiểm tra, trạng thái và việc tiếp theo.
Reviewer nêu vị trí, tác động, cách tái hiện. Implementer chỉ sửa nhận xét đã xác minh.
Nếu một CLI không hoạt động, ghi lý do và dùng hướng dẫn hai terminal; không tạo báo cáo giả cho agent đó.
