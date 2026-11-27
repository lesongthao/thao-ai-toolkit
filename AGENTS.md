# Quy Tắc Làm Việc — Thao AI Toolkit 2.4.0

Bộ **13 kỹ năng lõi thực chiến** và **hệ thống Harness thuần Python 3.12 stdlib** (`tk.py`, `workspace_hub`, `diff_impact`, `janitor`, `deadcode_scan`, `git_files`, `memory_db`, `memory_store`, `repo_graph`, `repo_map`, `check`, `init_project`, `doctor`, `memory_hook`, `toolkit_mcp`).
Giao tiếp bằng tiếng Việt rõ ràng; giải thích ngắn gọn thuật ngữ kỹ thuật khi cần.

## 1. Chu Trình Thực Thi & Tối Ưu Ngữ Cảnh
- **Radar & Phễu đọc mã 3 tầng (`75–92%` tiết kiệm token):** Dùng `tk.py ws` khi ở không gian mẹ `AI_Workspace`; trong kho dự án dùng `tk.py map` (PageRank + FastAPI route/TS methods) → `tk.py outline` → `tk.py sym`, hoặc `tk.py search --query "..."`.
- **Phân tích tác động, Giao diện, Dọn rác & Kiểm định:** Dùng `tk.py diff` xem hàm AST bị chạm + *Blast Radius*; dùng `tk.py ui` cài preset thương mại và triệt AI Slop UI; dùng `tk.py clean` rà soát bộ đệm, bản dựng `out/dist`, `.venv` ngủ đông và mã mồ côi; dùng `tk.py bundle` và `eval_gate.py` cho ML/Eval AI.
- **Bộ nhớ phân tầng & Bàn giao tự động:** Tự tổng hợp trạng thái các dự án con khi mở `AI_Workspace`; ghim quy ước bất biến (`--pin`), dọn bàn giao cũ (`tk.py mem curate --apply`), và chốt phiên bằng `tk.py handoff`.
- **Kiểm tra thích ứng theo Git:** Dùng `tk.py check --root <du_an> --changed` trên kho nhóm nhiều thành viên, hoặc `tk.py check --root . --strict` trên `2_Toolkit`.
- **Đội hình `/swarm`:** Chỉ kích hoạt khi người dùng chủ động gọi `/swarm` (áp dụng `thao-swarm-squad`, chia phạm vi tệp độc quyền).

## 2. An Toàn & Bằng Chứng
- Không bịa số liệu, nguồn tham khảo hoặc kết quả kiểm thử; phân biệt rạch ròi số liệu giả lập (`mock`) và dữ liệu đo thật.
- Không tự `reset`, `clean`, xóa tệp hoặc ghi đè thay đổi ngoài phạm vi nhiệm vụ.
- Không tự `commit`, `push`, `deploy` hoặc nâng quyền hệ thống; không đọc `auth.json` hay đưa khóa bí mật (`.env`, token, mật khẩu) vào mã, log, `memory.db` hay Git.

## 3. Cổng Chất Lượng (Phương án B `400/600` & hàm `<= 60` dòng)
- Python 3.12+, toàn bộ công cụ trong `tools/` chỉ dùng thư viện chuẩn (`dependencies = []`), đầy đủ *Type Hints*; giữ tệp logic khuyến nghị `<= 400` dòng (cảnh báo), tối đa `600` dòng (miễn chặn cho `tests/`) và mỗi hàm gọn `<= 60` dòng.
- Luôn kiểm chứng bằng `python -X utf8 -B tools/audit.py --root .`, `python -X utf8 -B tools/tk.py check --root . --strict`, `unittest` và `sync_skills.py` xem trước trước khi hoàn tất.
