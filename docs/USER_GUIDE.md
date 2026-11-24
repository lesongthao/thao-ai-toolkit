# Hướng dẫn 1.0.0

## 1. Cài đặt plugin, hook & MCP toàn cục
1. Đồng bộ 12 kỹ năng lõi + `SessionStart` hook sang `thao-vibe-coding` và đăng ký MCP `toolkit-memory`:
   `python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp`
2. Trong VS Code, bấm `Ctrl+Shift+P` → `Developer: Reload Window` để nạp hook & MCP mới.

## 2. Dùng đồ nghề hằng ngày
- **Tiết kiệm token đọc dự án lớn:**
  `python -X utf8 -B tools/repo_map.py map --root ../du-an`
  `python -X utf8 -B tools/repo_map.py symbol --root ../du-an --file src/app.py --name main`
- **Kiểm tra chất lượng tổng hợp 1 lệnh trước khi bàn giao:**
  `python -X utf8 -B tools/check.py --root ../du-an`
- **Khởi tạo dự án mới chuẩn sạch:**
  `python -X utf8 -B tools/init_project.py --template fastapi-api --target ../du-an --apply`
- **Quản lý bộ nhớ dự án SQLite FTS5:**
  `python -X utf8 -B tools/memory_store.py save --project ../du-an --kind decision --title "Auth" --body "Dùng JWT Bearer"`
  `python -X utf8 -B tools/memory_store.py search --query "jwt" --project ../du-an`
- **Đồng bộ kỹ năng vào dự án khác:** xem chi tiết tại [Đồng bộ](SYNC.md).
