# Đặc tả 1.0.0 — Thao AI Toolkit

Người dùng: kỹ sư và học viên phát triển Python 3.12+, AI/RAG/CV, Web UI/Game 3D và Hệ thống nhúng/IoT trên Windows.

## 1. Phạm vi cốt lõi
- **12 kỹ năng lõi tiếng Việt (`skills/`):** Chia theo 5 gói (`core`, `web`, `ai`, `embedded`, `devops`) kèm `135` tài liệu chuyên sâu được lập chỉ mục tại `reference-index.json`.
- **Bộ đồ nghề chạy thật thuần Python stdlib (`tools/`):**
  - `memory_store.py` + `memory_hook.py`: SQLite WAL FTS5 lưu/truy vấn ngữ cảnh theo dự án và tự nạp qua hook `SessionStart`.
  - `repo_map.py`: Sinh bản đồ AST giảm 70–90% token đọc mã (`map`, `symbol`, `pack`).
  - `check.py`: Cổng kiểm tra tổng hợp 1 lệnh (cảnh báo `> 300`, chặn `> 500` dòng cho tệp logic ngoài `tests/`, Type Hints, bí mật `.env`, UI Slop, Markdown/Mermaid, Game 3D).
  - `init_project.py`: Khởi tạo khung `python-cli`, `fastapi-api`, `web-ui`, `esp32-iot`.
  - `toolkit_mcp.py`: Máy chủ MCP nội bộ `< 20ms` cho Antigravity và Codex.
  - `audit.py`, `catalog_checks.py`, `sync_skills.py`, `sync_vibe_plugin.py`, `doctor.py`.

## 2. Ranh giới an toàn
- Mặc định `sync_skills.py` và `init_project.py` chạy xem trước (`dry-run`).
- Chặn đường dẫn thoát thư mục, symlink, `.env`, `auth.json` và chặn lưu chuỗi khóa bí mật vào `memory.db`.

## 3. Tiêu chí nghiệm thu
- `python -X utf8 -B tools/audit.py --root .` đạt 100% cho đủ 12 kỹ năng, mọi tệp logic Python `<= 500` dòng (khuyến nghị `<= 300`).
- `python -X utf8 -B -m unittest discover -s tests -v` đạt toàn bộ bộ kiểm thử (bao gồm `tests/test_practical_tools.py`).
- Xem thêm [kiến trúc](ARCHITECTURE.md), [hướng dẫn](USER_GUIDE.md) và [kiểm chứng](VALIDATION.md).
