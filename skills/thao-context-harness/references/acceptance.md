# Mẫu Đặc Tả Nghiệm Thu Trước Khi Code (*Specification-First Contract*)

> Nguồn tham chiếu: [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)

## 1. Khi nào cần viết đặc tả 5 dòng trước khi sửa?
Mọi tác vụ động vào từ **3 tệp trở lên**, thay đổi schema SQLite/API, hoặc chỉnh sửa luồng nghiệp vụ nhiều vai trò phải chốt 5 mục sau trước khi đặt tay viết mã:

| Mục đặc tả | Nội dung cần chốt rõ |
| :--- | :--- |
| **1. Đầu vào & Hợp đồng** | Định dạng `request` / CLI / Schema, kiểu dữ liệu tường minh, khóa lũy đẳng (*Idempotency Key*) nếu dễ gửi trùng |
| **2. Đầu ra & Lưu trữ** | Cấu trúc trả về, tên bảng/cột DB, điều kiện giữ nguyên tương thích dữ liệu cũ (*Migration*) |
| **3. Phân quyền & Ranh giới** | Bảng `Vai trò × Hành động` (VD: `guard` vs `manager`); danh tính `actor` luôn rút từ JWT phía máy chủ |
| **4. Trường hợp biên & Lỗi** | Hành vi khi rỗng, quá hạn (`timeout`), trùng khóa, mất mạng hoặc quyền không hợp lệ (`401/403/429`) |
| **5. Tiêu chí nghiệm thu** | Đường đi đúng + tối thiểu 2 ca sai/biên kèm lệnh kiểm thử thực tế bắt buộc đạt mã thoát `0` |

## 2. Mẫu kiểm tra đặc tả tính năng xác nhận cảnh báo / HITL
- **Hợp lệ:** Quản lý/bảo vệ đúng quyền gửi `/decision`, trạng thái chuyển từ `awaiting_approval` → `approved`, ghi đúng `confirmed_by` từ JWT và giữ nguyên sau khởi động lại server.
- **Sai quyền / Giả mạo:** Client tự chèn `role: "manager"` hoặc tài khoản không sở hữu ca bị từ chối `403`.
- **Lũy đẳng & Quá hạn:** Gửi lại cùng yêu cầu không tạo log kép; ca quá hạn bị chặn chuyển sang `expired` bởi `sweep-expired`, không tự duyệt.
