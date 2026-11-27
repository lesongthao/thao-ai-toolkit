---
name: thao-context-harness
description: "Quản lý ngữ cảnh, Radar không gian đa dự án (tk ws), phễu đọc mã 3 tầng + phân tích diff AST (tk diff), bộ nhớ phân tầng SQLite FTS5, bàn giao tự động, chẩn đoán 4 bước và học sâu Feynman."
---

# Điều Phối Ngữ Cảnh, Kế Hoạch & Gỡ Lỗi (`thao-context-harness`)

## 1. Phễu Đọc Mã 3 Tầng + ACI Diff & Search (`75–92%` tiết kiệm token)
1. **Tầng 0 — Radar Đa Dự Án (`ws`):** Khi mở thư mục tổng `AI_Workspace`, chạy `python -X utf8 -B tools/tk.py ws --root .` để xem nhánh Git, tệp `dirty` và ký ức từng dự án con.
2. **Tầng 1 — Bản đồ PageRank (`map`):** Chạy `tk.py map --root <du_an> [--focus "tu_khoa"]` (hoặc MCP `repo_map(mode="map")`) — tự động gắn nhãn route FastAPI (`[POST /...]`) và tóm tắt phương thức class TypeScript/Python.
3. **Tầng 2 & 3 — Mục lục (`outline`) & Trích hàm (`sym`):** Dùng `tk.py outline --file <duong_dan>` xem trọn các ký hiệu kèm khoảng dòng trước khi gọi `tk.py sym --name <Class.method>` đọc đúng phần thân cần sửa.
4. **Phân tích tác động & Tìm mã cô đọng (`diff` & `search`):** Chạy `tk.py diff --root <du_an>` để xem chính xác hàm AST vừa sửa, cảnh báo lộ bí mật và danh sách tệp phụ thuộc ngược (*Blast Radius*); chạy `tk.py search --query "..."` để tìm chính xác dòng kèm tên hàm bao quanh.

## 2. Bộ Nhớ Phân Tầng & Dọn Bàn Giao (`Tiered Memory`)
- **Quyết định bất biến (`--pin`):** Ghim tối đa 2–3 quy ước lõi của dự án; lưu lỗi hiểm vào `bugfix`/`gotcha` (không lưu secrets).
- **Bàn giao phiên duy nhất (`handoff` / `curate`):** Chạy `tk.py handoff --project <du_an> --summary "..." --next "..."` để tự gắn `branch@commit` và thay thế bản cũ; dùng `tk.py mem curate --project <du_an> [--apply]` khi cần dọn gọn các bản bàn giao cũ trùng lặp.

## 3. Chẩn Đoán 4 Bước, Cầu Dao 2 Lượt & Chế Độ Học Feynman
1. **Đặc tả trước sửa lớn:** Xem [mẫu đặc tả](references/acceptance.md). Khi anh Thao muốn học sâu hoặc soạn tài liệu đào tạo, áp dụng [mô hình học 5 góc nhìn Feynman & Autograder](references/feynman-study-and-lab-autograder.md).
2. **Chẩn đoán 4 bước:** Tái hiện → chạy `tk.py doctor --workspace <du_an>` kiểm tra môi trường/`hooks.json` → 1 giả thuyết kiểm chứng được → sửa tối thiểu kèm test hồi quy ([quy trình điều tra](references/diagnosis.md), [động cơ 4 bước](references/error-diagnosis-engine.md)).
3. **Cầu dao 2 lượt (*2-Strike Rule*):** Sửa 2 lần liên tiếp không thêm bằng chứng thì dừng để rà lại dữ liệu thật ([dừng sửa & bàn giao](references/checkpoint-resume.md)).

## Tham khảo theo nhu cầu
- [Mô hình học 5 góc nhìn Feynman & Autograder Lab](references/feynman-study-and-lab-autograder.md)
- [Quy chuẩn đầu ra trực diện](references/adhd-output-discipline.md)
- [Quản lý ngân sách ngữ cảnh & lượt chạy](references/context-budget-tracker.md)
- [Dừng sửa và bàn giao an toàn](references/checkpoint-resume.md)
- [Mẫu đặc tả nghiệm thu](references/acceptance.md)
- [Quy trình điều tra lỗi môi trường và trạng thái](references/diagnosis.md)
- [Quy trình chẩn đoán lỗi 4 bước](references/error-diagnosis-engine.md)
- [Mẫu bàn giao công việc](references/handover.md)
