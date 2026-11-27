# Phân Quyền Tệp & Kỷ Luật Gộp PR Đa Thành Viên (`Multi-Member Repo Hygiene`)

> Nguồn tham chiếu: quy tắc làm việc cốt lõi trong `AGENTS.md` của Thao AI Toolkit.

## 1. Nguyên Tắc Vàng Khi Làm Việc Chung 4–5 Thành Viên
Khi cùng phát triển trên nhánh `develop` với nhiều luồng song song (ví dụ nhóm `P-036` tách Camera / Backend / Dashboard / Model, hay nhóm `FourAE` 4 người), mọi xung đột ghép nhánh (*Merge Conflict*) đều bắt nguồn từ việc chạm vào tệp của người khác:

1. **Đóng băng tệp hợp đồng lõi (*Contract Freeze*):** Các tệp giao diện chung (`contracts.py`, `schemas.py`, `src/shared/ipc/contracts.ts`) chỉ được thay đổi theo thỏa thuận chung; khi thêm mô hình/detector mới, giữ nguyên 100% chữ ký `contracts.py` để đồng đội không bị gãy tích hợp.
2. **Nhánh dự phòng trước khi gộp (*Pre-Merge Backup Branch*):** Trước mỗi lượt hợp nhất nhánh lớn vào `origin/develop`, tạo một nhánh sao lưu cục bộ có dấu ngày (`git branch backup/<ten>-<YYYYMMDD>`) để bảo đảm đường lùi tức thì nếu phát sinh xung đột.
3. **Kiểm tra phạm vi chạm thực tế bằng `tk.py diff`:**
   ```powershell
   python -X utf8 -B tools/tk.py diff --root . --base origin/develop
   python -X utf8 -B tools/tk.py check --root . --changed --base origin/develop
   ```
   Xác minh không có thay đổi vô tình dính sang thư mục module của thành viên khác, không sót khóa bí mật và `0` lỗi trên các tệp vừa sửa.
