# Trạng thái dashboard camera

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

- Camera có định danh, khu vực và trạng thái kết nối; ảnh gần nhất phải phân biệt với luồng live.
- Danh sách cảnh báo có lọc mức độ và trạng thái, dấu thời gian và liên kết bằng chứng.
- Xác nhận: vô hiệu nút trong khi gửi, thông báo thành công/thất bại và không hiển thị thành công trước khi server chấp nhận.
- Khi reload hoặc đổi tab, trạng thái phải khớp dữ liệu từ server; tránh hai nguồn trạng thái mâu thuẫn.
- Bảo vệ và quản lý nhìn thấy thao tác phù hợp; backend vẫn kiểm quyền độc lập.

Tạo một luồng có thể dùng được trước khi thêm heatmap hoặc animation.
Nguồn: [React managing state](https://react.dev/learn/managing-state), [Playwright best practices](https://playwright.dev/docs/best-practices).
