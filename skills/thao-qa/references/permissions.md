# Mô Hình Phân Quyền, Cầu Nối Đọc Dữ Liệu & Bảo Mật Phía Máy Chủ

> Nguồn tham chiếu: [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · [Codex Sandbox & Approvals](https://learn.chatgpt.com/docs/agent-approvals-security)

## 1. Ma Trận Quyền & Luật Bất Biến Từ `P-036`
Lập rõ ma trận `Resource × Action × Role` cho mọi endpoint (VD: `guard` chỉ xem cảnh báo và xác nhận ca được phân, `manager` mới được `sweep-expired`, xem chi phí LLM và xuất CSV audit):
1. **Không bao giờ tin `actor` hay `role` từ Request Body:** Trên các endpoint `/analyze`, `/decision`, `/resume`, danh tính người duyệt và quyền hạn bắt buộc lấy từ đối tượng user đã giải mã từ **JWT phía máy chủ**, bỏ qua hoàn toàn trường giả mạo trong body.
2. **Startup Guard cho Production:** Khi khởi động ở môi trường sản xuất (`ENV=production`), chặn khởi chạy nếu phát hiện khóa ký JWT mặc định hoặc mật khẩu tài khoản demo/pilot còn để giá trị yếu/mặc định.
3. **Kiểm thử bảo mật tối thiểu:** Phải có ca test khi thiếu token (`401`), sai vai trò (`403`), truy cập chéo ID không thuộc phạm vi và gửi trùng yêu cầu phê duyệt.

## 2. Cầu Nối Chia Sẻ Dữ Liệu Giữa 2 Ứng Dụng Độc Lập (`fo4-soi-cau` ↔ `fo4-jackpot-hunter`)
- Khi ứng dụng phân tích B cần đọc trạng thái từ CSDL SQLite của ứng dụng A:
  - Mở kết nối **chỉ đọc tuyệt đối** (`sqlite3.connect(f"file:{path}?mode=ro", uri=True)`) kèm `contextlib.closing()` để không tranh chấp khóa ghi trên Windows.
  - Luôn ẩn/che các trường mật khẩu và không lưu bản sao bí mật lâu dài khi kết thúc phiên đọc.
