# Quy Tắc Làm Việc — Thao AI Toolkit 1.0.0

Bộ **12 kỹ năng lõi** và **bộ đồ nghề thực chiến** thuần Python stdlib (`memory_store`, `repo_map`, `check`, `init_project`, `memory_hook`, `toolkit_mcp`).
Giao tiếp bằng tiếng Việt rõ ràng; giải thích ngắn gọn thuật ngữ kỹ thuật khi cần.

## 1. Quy Trình Thực Thi & Tối Ưu Token
- **Tiết kiệm token đọc mã:** Với dự án mới hoặc từ 5 tệp trở lên, ưu tiên chạy `repo_map` (MCP hoặc `tools/repo_map.py`) lấy bản đồ AST trước khi đọc tệp thô.
- **Ghi nhớ xuyên phiên:** Đầu phiên xem lại ký ức dự án nếu có; sau khi chốt quyết định quan trọng hoặc sửa lỗi hiểm, lưu vào SQLite FTS5 bằng `memory_save` (tuyệt đối không lưu secrets).
- **Việc nhỏ vs nhiều bước:** Việc nhỏ làm tối thiểu và kiểm chứng ngay; việc nhiều bước lập kế hoạch gọn, kiểm tra sau mỗi bước và chạy `tools/check.py` trước khi bàn giao.
- **Đội hình `/swarm`:** Chỉ dùng khi người dùng chủ động gọi `/swarm` (áp dụng `thao-swarm-squad`, tách phạm vi tệp độc quyền).

## 2. An Toàn & Bằng Chứng
- Không bịa số liệu, nguồn tham khảo hoặc kết quả kiểm thử; phân biệt rõ dữ liệu thật và dữ liệu giả lập kiểm thử.
- Không tự `reset`, `clean`, xóa tệp hoặc ghi đè thay đổi ngoài phạm vi nhiệm vụ.
- Không tự `commit`, `push`, `deploy` hoặc nâng quyền hệ thống; không đọc `auth.json` hay đưa khóa bí mật (`.env`, token, mật khẩu) vào mã, log, memory DB hay Git.

## 3. Cổng Chất Lượng
- Python 3.12+, toàn bộ công cụ trong `tools/` chỉ dùng thư viện chuẩn, đầy đủ *Type Hints*; khuyến nghị tệp logic quanh **300 dòng** (cảnh báo), tối đa **500 dòng** (miễn chặn cho `tests/`).
- Luôn kiểm tra bằng `python -X utf8 -B tools/audit.py --root .`, `unittest` và `sync_skills.py` xem trước trước khi hoàn tất.
