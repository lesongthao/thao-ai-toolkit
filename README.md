# Thao AI Toolkit 2.4.0

Bộ **13 kỹ năng kỹ thuật chuyên sâu** kết hợp **Harness & ACI thực chiến thuần Python 3.12+ stdlib** (`dependencies = []`, chạy tức thì `< 80ms` qua CLI `tk.py` hoặc MCP `toolkit-memory`):

- **CLI 1 cửa (`tools/tk.py`):** Hợp nhất `ws`, `map`, `outline`, `sym`, `diff`, `search`, `ui`, `clean`, `bundle`, `handoff`, `brief`, `mem`, `check`, `init`, `doctor`.
- **Dọn Rác & Phát Hiện Đồ Thừa 3 Tầng (`tools/janitor.py` & `tools/deadcode_scan.py`):** Lệnh `tk.py clean` rà soát bộ đệm ẩn (`__pycache__`, `.upgrade-backups`), gói đóng gói nặng (`out/`, `dist/`), môi trường `.venv`/`node_modules` ngủ đông và điểm mặt module mồ côi (`0` lượt import), tệp vá tạm hay gói cài thừa, kèm khóa cứng không bao giờ xóa tệp đang được Git quản lý.
- **Thiết kế Giao Diện Chuẩn Thương Mại (`super-frontend-ui` & `tk.py ui`):** Bốn bộ CSS Preset dựng sẵn (`linear-dark`, `stripe-editorial`, `industrial-ops`, `showcase-concierge`), mẫu khởi tạo `concierge-demo`, khóa font tiếng Việt + `tabular-nums`, và bộ kiểm toán triệt dấu `—`, chuỗi `·`, icon Unicode giả, IN HOA thô và CSS vá chồng `!important`.
- **PageRank AST Repo-Map (`tools/repo_map.py` + `tools/repo_graph.py`):** Quét theo `git ls-files` và xếp hạng đồ thị PageRank; gắn nhãn sẵn FastAPI routes (`[POST /...]`), `@tool` và phương thức class TypeScript (`Lstart-Lend`), bỏ qua thư mục đóng gói (`out/`, `.vite/`, `node_modules/`), tiết kiệm `75–92%` token.
- **Phân tích tác động Git & Tìm kiếm ACI (`tools/diff_impact.py`):** `tk.py diff` xác định đúng hàm AST vừa sửa, rò rỉ bí mật trên dòng `+` và danh sách tệp phụ thuộc ngược (*Blast Radius*); `tk.py search` trả dòng khớp kèm tên hàm bao quanh.
- **Kiểm toán ML/Colab & Đánh giá AI (`super-quant-ml` + `eval_gate.py`):** Kiểm tra rò rỉ nhóm/tương lai tập chia ML, CRC32/SHA-256 gói ZIP Colab, chặn số liệu `mock`, tính Wilson CI, Cohen's Kappa và Paired Bootstrap không phụ thuộc ngoài.
- **Không gian Mẹ Đa Dự Án (`tools/workspace_hub.py`) & Bộ nhớ Phân tầng (`tools/memory_store.py`):** Khi mở thẳng `AI_Workspace`, `SessionStart` tự tổng hợp ký ức các dự án con hoạt động gần nhất và `tk.py ws` lập Radar nhánh Git + tệp `dirty`.
- **Cổng kiểm tra chuẩn `400/600` (`tools/check.py`) & `doctor.py`:** Kiểm định giới hạn tệp (`<= 400` cảnh báo, `<= 600` chặn cứng, hàm `<= 60` dòng), Type Hints, `.env`, UI WCAG, Markdown/Mermaid, Game 3D và cấu trúc `hooks.json`.

## Cài đặt & Kiểm định
```powershell
python -X utf8 -B tools/tk.py doctor
python -X utf8 -B tools/audit.py --root .
python -X utf8 -B -m unittest discover -s tests -v
python -X utf8 -B tools/tk.py check --root . --strict
python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp
```

## Quy trình làm việc hằng ngày với `tk.py`
```powershell
python -X utf8 -B tools/tk.py ws --root ..
python -X utf8 -B tools/tk.py map --root ../du-an --focus "api"
python -X utf8 -B tools/tk.py diff --root ../du-an
python -X utf8 -B tools/tk.py search --root ../du-an --query "interrupt"
python -X utf8 -B tools/tk.py check --root ../du-an --changed
python -X utf8 -B tools/tk.py handoff --project ../du-an --summary "Xong API" --next "Viết test tải"
```

## Tài liệu & Hồ sơ
[Hướng dẫn](docs/USER_GUIDE.md) · [Gói 13 kỹ năng](packs.json) · [Đặc tả](docs/PRD.md) · [Kiến trúc](docs/ARCHITECTURE.md) · [Kiểm chứng](docs/VALIDATION.md) · [Đồng bộ](docs/SYNC.md) · [Bàn giao](docs/HANDOVER.md) · [Nguồn tham chiếu](sources.json) · [Giấy phép](NOTICE.md).
Hồ sơ tùy chọn: [mặc định](profiles/default.json), [học tập](profiles/learn.json), [ví dụ phần cứng](profiles/thao.example.json).
