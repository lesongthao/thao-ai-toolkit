# Phân Loại Nguyên Nhân Gốc & Chẩn Đoán 4 Bước (*Systematic Debugging*)

> Nguồn tham chiếu: [Superpowers Systematic Debugging (MIT)](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging)

## 1. Bốn bước chẩn đoán bắt buộc (không sửa mò)
1. **Tái hiện tất định:** Ghi chính xác lệnh, dữ liệu đầu vào và thông báo lỗi gốc đầu tiên (chứ không phải chuỗi lỗi dây chuyền phía sau).
2. **Kiểm tra môi trường & Hooks:** Chạy `python -X utf8 -B tools/tk.py doctor --workspace .` để loại trừ sai trình thông dịch (`.venv` vs Python hệ thống), sai ABI `better-sqlite3` (Node vs Electron) hoặc cấu hình `.agents/hooks.json` lỗi.
3. **Đặt đúng 1 giả thuyết kiểm chứng được:** Xác định tại ranh giới nào dữ liệu biến dạng bằng `tk.py diff` hoặc nhật ký đo thực tế.
4. **Sửa tối thiểu + Kiểm thử hồi quy:** Viết ca kiểm thử tái hiện lỗi đỏ trước khi vá, sửa đúng nguyên nhân gốc, chạy lại lệnh kiểm chứng đạt mã thoát `0` và lưu `bugfix`/`gotcha` vào `memory.db`.

## 2. Bảng tra cứu 5 nhóm lỗi hay gặp trên Windows + AI/CV

| Nhóm lỗi | Triệu chứng phổ biến | Bước kiểm tra nhanh nhất |
| :--- | :--- | :--- |
| **Environment / ABI** | `ModuleNotFoundError`, `NODE_MODULE_VERSION` mismatch | Kiểm tra `sys.executable`, tiến trình `electron.exe` đang mở và `npm rebuild` |
| **Windows File Lock** | `PermissionError [WinError 32]` trên SQLite / file `.node` | Kiểm tra kết nối SQLite đã bọc `contextlib.closing()`, bật `WAL` + `busy_timeout=3000` |
| **Encoding / EOL Drift** | Sai dấu tiếng Việt, lệch SHA-256 giữa Windows và CI Linux | Truyền `-X utf8`, mở tệp `encoding="utf-8-sig"`, đặt `* text=auto eol=lf` trong `.gitattributes` |
| **Data / State Sync** | `NaN`, nhãn lệch vị trí, dữ liệu cũ đè dữ liệu mới | Đối chiếu trước/sau chuyển đổi, kiểm tra tính lũy đẳng khi gửi trùng |
| **Hook / MCP Silent Fail** | Hook `SessionStart`/`PreInvocation` im re không chạy | Chạy `tk.py doctor --workspace .` kiểm tra phân biệt schema phẳng vs `{matcher, hooks}` |
