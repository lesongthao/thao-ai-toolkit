---
name: thao-handoff
description: "Bàn giao giữa Codex, Antigravity hoặc hai phiên làm việc; dùng khi chuyển người thực hiện, review hoặc lưu trạng thái cuối phiên."
---

# Bàn giao qua artifacts

1. Ghi mục tiêu đã thống nhất, phạm vi tệp và tiêu chí nghiệm thu.
2. Ghi Git base/commit nếu có, trạng thái working tree và thay đổi chưa commit cần giữ.
3. Ghi lệnh đã chạy, kết quả, giả định, điểm chưa kiểm chứng và bước tiếp theo.
4. Người nhận đọc yêu cầu và kiểm lại các kết luận quan trọng từ artifact; không mặc định mọi kết luận của agent trước là đúng.
5. Mỗi lượt chỉ có một người sửa cùng tập tin. Review không đồng nghĩa tự phê duyệt deploy, push hay mở rộng quyền.

Dùng [mẫu bàn giao](references/handover.md). Bộ nhớ là tệp cần đọc lại, không phải bộ nhớ tự động dùng chung giữa các model.
