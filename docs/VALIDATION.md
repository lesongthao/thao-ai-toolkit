# Kết quả kiểm tra — 2026-11-14

## Kết quả cuối của lượt xây dựng

| Kiểm tra | Kết quả và phạm vi |
|---|---|
| python -X utf8 -B -m unittest discover -s tests -v | 33 ca: 31 đạt, 2 bỏ qua do Windows không cho tạo symlink thật |
| Ruff 0.17.5 trên tools/ và tests/ | All checks passed; không cài package toàn máy |
| tools/audit.py --root . --json | ok=true, 8 skill, không lỗi cấu trúc/link/cú pháp/registry |
| quick_validate.py của skill-creator | Cả 8 skill hợp lệ; dùng -X utf8 để validator đọc tiếng Việt đúng trên Windows |
| Sync áp dụng vào .agents/skills | 16 tệp skill/reference và 1 manifest đã ghi |
| Sync chạy lại | actions=[]; không thay đổi tệp |
| Doctor | Python 3.12.10, Git 2.56.0.windows.4, Node 26.13.1, Codex 0.169.0, agy 1.5.9 ở lần kiểm tra cuối |
| Antigravity CLI thực | Một lượt ngắn hoàn tất, có response và exit 0 |
| Codex CLI thực | Đọc response Antigravity làm context và trả nhận xét, exit 0 |

Công cụ offline không cần credentials. Các lượt CLI thực dùng phiên đăng nhập sẵn có và hạn mức của người dùng sau phê duyệt đúng lệnh.
Chi tiết trao đổi, lần OS chặn CLI và lần timeout thật có trong [báo cáo CLI](AGENT-EXCHANGE-RESULTS.md).

## Review và sửa lỗi

Reviewer nguồn kiểm chứng license/revision bằng GitHub connector.
Reviewer code độc lập kiểm tra tooling/skills, sau đó tìm ra ba lỗi trong công cụ nối CLI.
Đã sửa và thêm ca hồi quy cho: đường dẫn bí mật viết hoa trên Windows, tool soft-denial trong stdout và lỗi taskkill.
Thêm kiểm tra transcript sinh trong .runs không bị coi là tài liệu nguồn, trong khi Python lỗi nằm trong skill vẫn bị audit phát hiện.
Không đổi toàn bộ test thành PASS: hai ca symlink thật vẫn SKIP. Có kiểm tra mô phỏng nhánh chặn symlink.

## Giới hạn
- Skill chưa có benchmark so sánh năng suất hoặc chi phí trên nhiều dự án.
- Sync thay từng tệp; chưa phải transaction nhiều tệp và chưa khóa hai tiến trình đồng thời.
- Bộ nhận diện secret và parser Markdown/YAML là subset được mô tả trong tài liệu.
- Không đánh giá kết quả phát hiện sự kiện camera, triển khai production hay thông tin cá nhân thật.
- Mỗi lượt CLI chỉ là phản hồi kỹ thuật; result.json vẫn verified=false. Bằng chứng nghiệm thu do các kiểm tra ở bảng trên cung cấp.
- Preview mặc định và timeout không tạo giới hạn cứng về token/chi phí của nhà cung cấp.
