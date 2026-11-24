# Dừng sửa và bàn giao an toàn
> Trạng thái: hướng dẫn đã rà soát; không có cơ chế tự xóa hoặc reset Git.

Sau nhiều lần sửa không tạo thêm bằng chứng, hoặc khi tác tử phụ gặp sự cố hạ tầng (mất kết nối/bị chặn quyền đọc trong sandbox), dừng chỉnh và ghi rõ:
- Thao tác tái hiện, lỗi ban đầu, kết quả kiểm tra và đường dẫn log lỗi (ví dụ trong `.runs/`).
- Các giả thuyết đã loại trừ, trạng thái thay đổi hiện tại và bước điều tra hoặc gói Artifact đề xuất cho lượt kế tiếp.
- Tệp do agent sửa, tệp bằng chứng theo phase (`docs/proof/phase-N/`) và thay đổi người dùng cần giữ.

Không tự tạo commit gom cả repo. Không tự reset/clean vì có thể mất công việc chưa lưu.
Nếu cần quay lại bản cũ, chuẩn bị diff cụ thể, xác định chủ sở hữu thay đổi và chỉ thực hiện trong phạm vi được giao.
Sau khi kiểm chứng đạt tại một phase, nhắc người dùng chốt commit và gắn tag đúng phase đó trước khi sang giai đoạn tiếp theo.
Có thể dùng worktree (thư mục làm việc Git riêng) khi dự án cho phép, nhưng không coi nó là sandbox.
Giới hạn số lần sửa do task quy định; không gắn một số cố định cho mọi dự án.
