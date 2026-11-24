# Danh Sách Kiểm Tra Trạng Thái Giao Diện Giám Sát & Vận Hành

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [React Managing State](https://react.dev/learn/managing-state) · [Playwright Best Practices](https://playwright.dev/docs/best-practices) · [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937)

---

## 1. Đồng Bộ Một Nguồn Sự Thật Duy Nhất (*Single Source of Truth*)

- **Không nhân bản trạng thái mâu thuẫn:** Tránh lưu cùng một danh sách cảnh báo ở cả biến cục bộ lẫn bộ nhớ đệm toàn cục không đồng bộ. Khi tải lại trang (`F5`) hoặc chuyển thẻ (*Tab*), giao diện phải khôi phục đúng bộ lọc từ tham số URL (`?severity=critical&status=open`) và dữ liệu mới nhất từ máy chủ.
- **Tách bạch luồng trực tiếp (*Live Stream*) và ảnh chụp tĩnh (*Last Snapshot*):** Mỗi ô camera hoặc thẻ cảm biến phải ghi rõ định danh thiết bị, vị trí lắp đặt và tuổi của bản tin gần nhất (`last_seen`). Nếu quá ngưỡng mất tín hiệu, chuyển ngay sang trạng thái `MẤT KẾT NỐI` thay vì giữ nguyên con số cũ gây hiểu lầm.

---

## 2. Chuẩn Xác Nhận Hành Động & Phản Hồi Máy Chủ

1. **Không báo thành công lạc quan giả tạo (*No Fake Optimistic Success*) cho lệnh vật lý/bảo mật:** Với thao tác đóng cắt thiết bị, xóa dữ liệu hoặc duyệt cảnh báo, chỉ hiển thị thông báo thành công sau khi máy chủ trả mã xác nhận `2xx`.
2. **Khóa nút trong lúc chờ phản hồi:** Vô hiệu hóa nút bấm (`disabled`), giữ nguyên kích thước nút và đổi nhãn sang *"Đang xử lý…"* để ngăn gửi trùng 2 lệnh liên tiếp.
3. **Phân quyền thực sự nằm ở Backend:** Giao diện ẩn/khóa nút theo vai trò (`viewer` vs `operator`) chỉ nhằm hỗ trợ trải nghiệm; mọi API phía sau vẫn phải kiểm tra quyền độc lập.

---

## 3. Khả Năng Tiếp Cận & Kiểm Thử Đầu-Cuối

- Mọi mức độ cảnh báo phải có **nhãn chữ + biểu tượng khác hình dạng** (`[KHẨN CẤP]`, `[CẢNH BÁO]`, `[ỔN ĐỊNH]`), không bao giờ chỉ phân biệt bằng màu xanh/đỏ.
- Toàn bộ số liệu đo đạc, bộ đếm thời gian và bảng điểm bật `tabular-nums` để không rung cột khi cập nhật liên tục.
- Khi cần hệ màu OKLCH, quy trình thiết kế 2 lượt chống AI Slop hoặc mẫu giao diện chuyên biệt cho IoT ISA-101 / AI RAG / Streamlit, kết hợp cùng kỹ năng `super-frontend-ui`.
