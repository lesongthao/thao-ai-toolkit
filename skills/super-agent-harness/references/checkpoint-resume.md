# Dừng sửa và bàn giao an toàn
> Trạng thái: hướng dẫn đã rà soát; không có cơ chế tự xóa hoặc reset Git.

Sau nhiều lần sửa không tạo thêm bằng chứng, dừng chỉnh và ghi:
- Thao tác tái hiện, lỗi ban đầu, kết quả kiểm tra.
- Các giả thuyết đã loại trừ, thay đổi hiện tại và bước điều tra tiếp.
- Tệp do agent sửa và thay đổi người dùng cần giữ.

Không tự tạo commit gom cả repo. Không tự reset/clean vì có thể mất công việc chưa lưu.
Nếu cần quay lại bản cũ, chuẩn bị diff cụ thể, xác định chủ sở hữu thay đổi và chỉ thực hiện trong phạm vi được giao.
Có thể dùng worktree (thư mục làm việc Git riêng) khi dự án cho phép, nhưng không coi nó là sandbox.
Giới hạn số lần sửa do task quy định; không gắn một số cố định cho mọi dự án.
