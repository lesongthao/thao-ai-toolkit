# Mẫu Bàn Giao Phiên Chuẩn (*Single-Source Structured Handover*)

> Nguồn tham chiếu: [Codex CLI Reference](https://learn.chatgpt.com/docs/cli/reference) · [Antigravity CLI Headless](https://antigravity.google/docs/cli/headless/)

## 1. Quy tắc một bản bàn giao sống (*Zero Stale Handoffs*)
- **Không xếp chồng hàng chục bản ghi `Handoff 1, Handoff 2...` ngang hàng nhau** trong bộ nhớ hoặc thư mục `docs/`: khi chuyển ca hoặc chuyển AI (Antigravity ↔ Codex), dùng `tk.py handoff` để hệ thống tự gắn `branch@commit` và đánh dấu `superseded` mọi bản bàn giao cũ hơn.
- Nếu dự án nhóm yêu cầu lưu tệp `docs/HANDOVER.md`, giữ bản tóm tắt mới nhất ở ngay đầu tệp và đánh dấu rõ các phần trước đã hết hiệu lực.

## 2. Khung 6 trường của một bản bàn giao đủ ngữ cảnh chuyển tiếp

| Trường | Thông tin bắt buộc phải rõ |
| :--- | :--- |
| **1. Trạng thái Git** | Tên nhánh hiện tại, mã commit gốc (`HEAD`), số tệp `dirty` và nhánh backup (nếu vừa gộp PR) |
| **2. Kết quả đã chốt** | Hạng mục hoàn thành kèm số liệu thực đo (tránh nói chung chung *"đã xong"*) |
| **3. Lệnh & Kết quả kiểm chứng** | Lệnh vừa chạy sau lần sửa cuối (`pytest`, `unittest`, `tsc`, `tk.py check --changed`), số ca đạt/bỏ qua |
| **4. Ranh giới tệp & Khóa** | Những tệp bị khóa/không được chạm (VD: `contracts.py`) hoặc bản ghi SHA-256 trọng số đã chốt |
| **5. Chưa kiểm chứng / Bẫy** | Những phần bị môi trường chặn hoặc giả định cần kiểm tra ở môi trường đích (VD: thiếu GPU thật) |
| **6. Bước tiếp theo** | Tối đa 1–3 việc cụ thể cho phiên kế tiếp |

```powershell
python -X utf8 -B C:/Users/Thao/AI_Workspace/2_Toolkit/tools/tk.py handoff --project . --summary "Đã chốt ... (327 tests PASS)" --next "Chạy kiểm tra thực tế trên..." --verify "pytest tests/ -q"
```
