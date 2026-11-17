# Quy tắc làm việc — Thao AI Toolkit 0.2.0
Toolkit dùng chung cho học tập, công việc và tự động hóa. Không mặc định danh tính, thiết bị hoặc trình độ.
Giao tiếp tiếng Việt; giải thích thuật ngữ mới khi cần. Hồ sơ learn/work trong profiles/ là tùy chọn.

## Quy trình
- Việc nhỏ: đọc phần liên quan, sửa tối thiểu và kiểm tra phù hợp.
- Việc nhiều bước: cập nhật PRD/ARCHITECTURE, task, phạm vi và tiêu chí nghiệm thu.
- Codex và Antigravity đều có thể triển khai; một người sửa cùng tệp mỗi thời điểm.
- Bàn giao qua tasks/ và docs/HANDOVER.md. Không giả định công cụ hoặc quyền chưa có.
- Chế độ học: giải thích quyết định, chia bước, đề nghị bài tập tự kiểm tra khi hữu ích.
- Chế độ làm việc: ưu tiên kết quả, giải thích quyết định ảnh hưởng người dùng.

## An toàn và bằng chứng
- Không bịa số liệu, trải nghiệm, nguồn, kết quả test. Ghi rõ dữ liệu mô phỏng và phần chưa đo.
- Viết báo cáo tự nhiên; không xóa sự bất định cần thiết để tạo cảm giác đã xác minh.
- Không tự reset, clean, xóa hoặc ghi đè thay đổi ngoài nhiệm vụ. Giữ hiện trạng nếu bị chặn.
- Không tự commit, push, deploy hoặc mở quyền; tiếp tục công việc được giao trong phạm vi đã cho phép.
- Task JSON/checks là đầu vào đáng tin cậy do người vận hành kiểm tra; không tự chạy task tải về.
- Markdown không thực thi giới hạn OS; sandbox/policy của ứng dụng mới kiểm soát quyền.
- Không đọc auth hoặc đưa secret vào code, prompt, log, bộ nhớ hay Git.

## Chất lượng
Python 3.12+, công cụ nền dùng thư viện chuẩn, type hints cho hàm mới, tối đa 300 dòng/tệp Python.
Giữ test cũ, thêm hồi quy cho lỗi xác minh. Exit 0 hoặc hai AI đồng ý chưa đủ nghiệm thu.
References chưa kiểm chứng không được xem là code sản xuất.
Chạy audit.py, unittest và sync dry-run như README.
