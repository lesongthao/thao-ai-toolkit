# Kiểm chứng hiện tại (2.4.0) và lịch sử

## Củng cố Windows — 29/11/2026

118/118 test đạt, không bỏ qua; kiểm tra thường và `--strict` đạt 0 lỗi, 0 cảnh báo. Xem [báo cáo Windows](WINDOWS_HARDENING.md) để đối chiếu lỗi đã sửa, phạm vi kiểm thử, độ phủ dòng và lệnh chạy lại.

## Kiểm chứng bản 2.4.0 — 28/11/2026

| Lệnh kiểm chứng | Phạm vi xác nhận |
| --- | --- |
| `python -X utf8 -B tools/audit.py --root .` | Kiểm toán 13 kỹ năng lõi, liên kết Markdown, toàn bộ `145 references`, 4 CSS presets, `sources.json` và ngưỡng `400/600` dòng (`0` cảnh báo) |
| `python -X utf8 -B tools/tk.py check --root . --strict` | Kiểm tra nghiêm ngặt mã nguồn (`janitor.py`, `deadcode_scan.py`...), hàm `<= 60` dòng, Type Hints, bí mật `.env`, UI Anti-Slop, Markdown/Mermaid đạt `0` lỗi, `0` cảnh báo |
| `python -X utf8 -B -m unittest discover -s tests -v` | Toàn bộ kiểm thử hồi quy + `tests/test_v24_janitor.py` (khóa an toàn `git ls-files`, dọn `cache`/`build`/`dormant`, phát hiện mã mồ côi & gói thừa) |
| `python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp` | Đồng bộ 13 kỹ năng, `hooks.json` và MCP `toolkit-memory` 2.4.0 sang Antigravity & Codex |

### Giới hạn vận hành
- `tools/repo_graph.py` và `tools/deadcode_scan.py` phân tích tĩnh các chuỗi import/tham chiếu phổ biến; các module được nạp động qua biến môi trường hoặc plugin đăng ký ngoài mã nguồn cần kiểm tra thủ công trước khi xóa.
- Các ca symlink dùng giả lập loại tệp khi tài khoản Windows không có quyền tạo liên kết; junction được kiểm tra thật trong thư mục tạm.

---

## Lịch sử kiểm chứng trước đó
- **2.3.0 (28/11/2026):** Hệ thống UI chuẩn thương mại Anti-Slop, 3 CSS Presets & `tk.py ui` (`63` ca đạt, `2` ca symlink Windows skip).
- **2.2.0 (28/11/2026):** Công cụ ACI `diff`/`search`, Deep TS/FastAPI parser, `super-quant-ml` & `eval_gate.py` (`58` ca đạt, `2` ca symlink Windows skip).
- **2.1.0 (28/11/2026):** Phương án B (`400/600`), Umbrella `AI_Workspace` Hub và cổng `--strict` (`51` ca đạt).
- **2.0.0 (28/11/2026):** PageRank Repo-Map, Tiered Memory, Git `--changed` (`50` ca đạt).
- **1.0.0 (25/11/2026):** Tinh gọn 12 kỹ năng lõi và 5 công cụ stdlib (`45` ca đạt).
