# Kiểm chứng hiện tại (1.0.0) và lịch sử

## Kiểm chứng bản 1.0.0 — 25/11/2026

| Kiểm tra | Phạm vi |
| --- | --- |
| `python -X utf8 -B tools/audit.py --root .` | Kiểm toán 12 kỹ năng lõi, liên kết Markdown, 135 references, cú pháp và giới hạn dòng Python (cảnh báo `> 300`, chặn `> 500`, miễn `tests/`) |
| `python -X utf8 -B -m unittest discover -s tests -v` | Kiểm thử đồng bộ manifest, cổng kiểm tra tiền bàn giao, kiểm toán Markdown/UI/Game 3D, cùng bộ test thực chiến mới `tests/test_practical_tools.py` |
| `python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp` | Đồng bộ 12 kỹ năng, cài `hooks.json` (`SessionStart`) và đăng ký MCP `toolkit-memory` |
| `python -X utf8 -B tools/sync_skills.py --root . --target-dir .agents/skills` | Xem trước đồng bộ kỹ năng theo gói không sửa tệp ngoài ý muốn |

### Giới hạn vận hành
- `tools/repo_map.py` trích xuất JS/TS/C++ bằng biểu thức chính quy nhẹ (chỉ Python dùng AST đầy đủ); với macro C++ phức tạp cần mở tệp gốc để kiểm chứng thêm.
- Các bài kiểm thử symlink trong `tests/test_toolkit.py` tự động bỏ qua trên Windows nếu hệ điều hành chưa cấp quyền tạo symlink.

---

## Lịch sử 0.2.0 — 2026-11-17 (tham khảo cũ)
- `unittest`: 52 ca (50 đạt, 2 bỏ qua symlink trên Windows); `tools/audit.py --root .`: đạt 27 skill.
