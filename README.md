# Thao AI Toolkit 1.0.0
Bộ **12 kỹ năng lõi thực chiến** kèm **4 đồ nghề chạy thật** bằng thư viện chuẩn Python 3.12+ (0 `.venv`, 0 phụ thuộc ngoài):
- **Bộ nhớ SQLite FTS5 (`tools/memory_store.py` + `tools/memory_hook.py`):** Ghi nhớ quyết định kiến trúc/lỗi khó xuyên phiên, tìm tiếng Việt BM25 và tự nạp đầu phiên qua Antigravity `SessionStart` hook.
- **Bản đồ AST Repo-Map (`tools/repo_map.py`):** Trích khung class/hàm kèm số dòng thay vì đọc thô toàn tệp — tiết kiệm 70–90% token.
- **Kiểm tra tổng hợp 1 lệnh (`tools/check.py`):** Quét giới hạn dòng (cảnh báo `> 300`, chặn `> 500`, miễn `tests/`), Type Hints, `.env`/secrets, UI Slop/A11y, Markdown/Mermaid và Game 3D.
- **Khởi tạo dự án nhanh (`tools/init_project.py`):** Tạo khung `python-cli`, `fastapi-api`, `web-ui`, `esp32-iot` sạch chuẩn chạy test ngay.
- **MCP Server siêu nhẹ (`tools/toolkit_mcp.py`):** Cấp 5 công cụ nội bộ tức thì (`memory_save`, `memory_search`, `repo_map`, `project_check`, `project_init`) cho Antigravity và Codex.

## Bắt đầu & Cài đặt
    python -X utf8 -B tools/doctor.py
    python -X utf8 -B tools/audit.py --root .
    python -X utf8 -B -m unittest discover -s tests -v
    python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp

## Dùng đồ nghề hằng ngày
    python -X utf8 -B tools/repo_map.py map --root ../du-an
    python -X utf8 -B tools/check.py --root ../du-an
    python -X utf8 -B tools/init_project.py --template fastapi-api --target ../du-an --apply
    python -X utf8 -B tools/memory_store.py save --project ../du-an --kind decision --title "SQLite WAL" --body "Dùng WAL cho ứng dụng cục bộ"
    python -X utf8 -B tools/sync_skills.py --root . --target-dir ../du-an/.agents/skills --pack core --apply

## Tài liệu & Hồ sơ
[Hướng dẫn](docs/USER_GUIDE.md), [gói 12 kỹ năng](packs.json), [đặc tả](docs/PRD.md), [kiến trúc](docs/ARCHITECTURE.md), [kiểm chứng](docs/VALIDATION.md), [đồng bộ](docs/SYNC.md), [bàn giao](docs/HANDOVER.md), [nguồn](sources.json), [giấy phép](NOTICE.md).
Hồ sơ [mặc định](profiles/default.json), [học tập](profiles/learn.json), [ví dụ](profiles/thao.example.json) là tùy chọn.
