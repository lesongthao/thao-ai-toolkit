# Đặc tả 2.4.0 — Thao AI Toolkit

Người dùng mục tiêu: kỹ sư và học viên phát triển hệ thống AI/CV/RAG, ML định lượng, Backend FastAPI, Desktop Electron/Web UI và Hệ thống nhúng/IoT trên Windows & Linux.

## 1. Kiến trúc giải pháp `2.4.0`
| Bài toán thực tế | Giải pháp kỹ thuật trong Toolkit `2.4.0` |
| --- | --- |
| Bản dựng `out/`, `.venv` bài Lab cũ và tệp mồ côi/vá tạm tích tụ ngầm tốn nhiều GB & nhiễu AI | `tools/janitor.py` + `tools/deadcode_scan.py` (`tk.py clean` 3 tầng có khóa `git ls-files`) |
| Giao diện AI hay dính em-dash `—`, chuỗi dot `·`, icon Unicode, IN HOA thô và thẻ lồng nhau | `tk.py ui` (`ui_slop_audit.py` + 4 preset CSS `linear-dark`, `stripe-editorial`, `industrial-ops`, `showcase-concierge`) |
| Đọc/review diff dài tốn token và dễ sót tệp bị ảnh hưởng chéo | `tools/diff_impact.py` (`tk.py diff`) báo chính xác hàm AST chạm, bí mật và *Blast Radius* |
| Bản đồ mã TS/FastAPI thiếu khoảng dòng class, phương thức TS và đường dẫn route | `tools/repo_graph.py` nhận diện `@router.<method>`, typed arrow component & `Lstart-Lend` TS |
| Thiếu công cụ kiểm toán tất định cho rò rỉ dữ liệu ML, gói ZIP Colab & LLM Judge | `super-quant-ml` (`ml_bundle_audit.py` / `tk.py bundle`) & `super-ai-rag-eval/scripts/eval_gate.py` |
| Mở thẳng `AI_Workspace` làm Hook trả rỗng hoặc tràn 20+ kho con | `tools/workspace_hub.py` (`tk.py ws`) tổng hợp 4 dự án con gần nhất & Radar kho Git |
| Tiêu đề bàn giao kiểu cũ không bị nhận diện khi dọn ngữ cảnh | `memory_store.curate_memories` + mở rộng bộ nhận diện `HANDOFF_HINT_RE` |

## 2. Ranh giới an toàn
- Mặc định `sync_skills.py`, `init_project.py` và `memory_store.curate` chạy xem trước (`dry-run`).
- Chặn đường dẫn thoát thư mục, symlink, `.env`, `auth.json` và chặn lưu/đóng gói chuỗi khóa bí mật.
- Giữ nguyên đúng **5 công cụ MCP** (không phình schema) và kích thước mỗi `SKILL.md` gọn theo *Progressive Disclosure*.

## 3. Tiêu chí nghiệm thu
- `python -X utf8 -B tools/audit.py --root .` đạt `13 skills`, `0` lỗi và `0` cảnh báo.
- `python -X utf8 -B tools/tk.py check --root . --strict` đạt **`0` lỗi và `0` cảnh báo**.
- `python -X utf8 -B -m unittest discover -s tests -v` đạt 100% toàn bộ bộ kiểm thử.
- Xem chi tiết tại [Kiến trúc](ARCHITECTURE.md), [Hướng dẫn](USER_GUIDE.md) và [Kiểm chứng](VALIDATION.md).
