---
name: thao-web-ui
description: "Thiết kế và sửa giao diện web theo nhiệm vụ người dùng; dùng cho grid camera, bảng cảnh báo, trạng thái tải/lỗi và thao tác xác nhận."
---

# Giao diện hỗ trợ quyết định

1. Xác định tác vụ và dữ liệu quan trọng trước khi chọn hiệu ứng hoặc bộ component.
2. Tìm component, design token và pattern sẵn có; giữ framework/package manager của dự án.
3. Thiết kế các trạng thái: tải, rỗng, lỗi, mất kết nối, có dữ liệu và đang gửi thao tác.
4. Chỉ dùng màu như một tín hiệu bổ sung; mức độ cảnh báo phải có chữ hoặc biểu tượng có nhãn.
5. Kiểm tra bàn phím, nhãn nút, tương phản và kích thước hiển thị phù hợp; xác minh bằng trình duyệt nếu có công cụ.

Không dùng việc ẩn nút làm cơ chế phân quyền backend. Không gọi video giả lập là phát hiện AI thực.
Với dữ liệu thay đổi liên tục, đọc [trạng thái giao diện](references/monitor-ui.md).
