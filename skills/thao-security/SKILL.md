---
name: thao-security
description: "Thiết kế hoặc rà soát quyền, dữ liệu nhạy cảm và hành động của agent; dùng khi thêm đăng nhập, vai trò, cảnh báo hoặc triển khai có dữ liệu thật."
---

# Quyền rõ ràng, kiểm tra được

1. Xác định người dùng, tài nguyên và hành động; ghi bảng quyền ngay trong đặc tả.
2. Kiểm quyền trên mỗi request ở backend, kể cả tài nguyên ảnh/bằng chứng; mặc định từ chối khi không có quyền phù hợp.
3. Phân biệt gợi ý AI với quyết định con người. Escalation có điều kiện phê duyệt và nhật ký; LLM không tự sửa chính sách quyền.
4. Kiểm cấu hình secret và log; .gitignore không ngăn agent đọc tệp và không xóa secret đã commit.
5. Với agent lập trình, mô tả giới hạn sandbox, công cụ và tác vụ đã được cấp; hướng dẫn Markdown không tự thực thi giới hạn hệ điều hành.

Thực hiện review bảo mật theo phạm vi, không tuyên bố hệ thống an toàn tuyệt đối sau một lần scan.
Đọc [ma trận quyền](references/permissions.md) khi tạo hai vai trò.
