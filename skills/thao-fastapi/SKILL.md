---
name: thao-fastapi
description: "Thiết kế hoặc sửa backend FastAPI/Pydantic cho API ứng dụng; dùng khi triển khai endpoint, schema và kiểm thử quyền hoặc trạng thái."
---

# Backend theo hợp đồng

Đọc cấu trúc hiện có và đặc tả trước khi chọn thêm package.

1. Ghi schema request/response và chuyển trạng thái nghiệp vụ; phân biệt authentication (ai) với authorization (được làm gì).
2. Kiểm tra quyền ở backend, xác thực dữ liệu bằng schema, không tin role do client tự gửi.
3. Tách xử lý nghiệp vụ khi nó cần kiểm thử độc lập. Chọn sync/async theo thư viện và tác vụ thực; xử lý video nặng không chặn event loop.
4. Cấu hình nạp từ môi trường hoặc .env cục bộ; với Pydantic v2, BaseSettings thuộc pydantic-settings.
5. Kiểm tra bằng interpreter của dự án: đường hợp lệ, dữ liệu sai, thiếu đăng nhập, sai quyền và trạng thái lặp có liên quan.

Đọc [ghi chú triển khai](references/api-contract.md) khi có lưu trữ, xử lý nền hoặc camera.
Đăng nhập Codex/Gemini để viết code không thay thế credentials mà ứng dụng cần khi gọi API.
