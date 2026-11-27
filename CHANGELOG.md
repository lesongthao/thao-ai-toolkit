# 2.4.0 — 2026-11-28 (Bộ Dọn Rác & Kiểm Toán Đồ Thừa 3 Tầng `tk.py clean`)
- **Dọn rác 3 tầng có khóa an toàn Git (`tools/janitor.py` + `tk.py clean`):** Quét dung lượng thực của bộ đệm (`cache`), thư mục bản dựng (`build` như `out/`, `dist/`) và môi trường `.venv`/`node_modules` ngủ đông (`dormant`); mặc định `dry-run` 100%, và khi bật `--apply` luôn kiểm tra `git ls-files` để không bao giờ xóa nhầm tệp thuộc Git.
- **Radar mã chết, tệp vá tạm & gói cài thừa (`tools/deadcode_scan.py`):** Tận dụng đồ thị import từ `repo_graph.py` và `tomllib` để chỉ điểm các module mồ côi (`0` lượt tham chiếu), script vá tạm bỏ quên (`*.patch`, `*transform*.mjs`), các tệp `HANDOFF_*.md` cũ chồng chéo và thư viện khai báo thừa trong `pyproject.toml`/`requirements.txt`/`package.json`.

# 2.3.0 — 2026-11-28 (Hệ Thống Giao Diện Chuẩn Thương Mại Anti-Slop + 3 CSS Presets + `tk.py ui`)
- **Ba bộ CSS Preset chuẩn thương mại (`skills/super-frontend-ui/assets/`):** Bổ sung `linear-dark.css` (Desktop/Electron), `stripe-editorial.css` (Web SaaS/Học viện) và `industrial-ops.css` (Camera AI/Telemetry ISA-101) khóa sẵn phông tiếng Việt (`Plus Jakarta Sans` / `Inter` + `JetBrains Mono` `tabular-nums`), bố cục phẳng hairline `1px` và chấm trạng thái `6px`.
- **Nâng cấp bộ lọc "Mùi Chữ, Dấu Câu & Hộp Chồng Hộp" (`ui_slop_audit.py` + `tk.py ui`):** Bắt dấu gạch ngang dài (`—`, `–`, `'---'`), chuỗi nối chấm (`·`, `•`), icon Unicode giả (`☀ ↻ ▶ ⚡`), nhãn IN HOA nhiều từ, mật độ bọc thẻ/pill dày (`CARD_NESTING_SOUP`), lạm dụng `!important`, font rơi về hệ điều hành (`CSS_RAW_SYSTEM_FONT`) và hiệu ứng glow/radial gradient.
- **Nâng cấp `init_project.py` (`web-ui`) & Tài liệu kiểm tra trực quan (`143` references):** Bổ sung quy trình kiểm tra 7 điểm ở `1440x900` và đồng bộ `tk.py ui presets|install|audit`.

# 2.2.0 — 2026-11-28 (Công cụ ACI Diff/Search, Deep TS/FastAPI Parser & Kỹ năng thứ 13 `super-quant-ml`)
- **Bộ phân tích sâu TypeScript & FastAPI (`tools/repo_graph.py`):** Tự động gắn nhãn endpoint FastAPI (`[POST /...]`, `@tool`) lên chữ ký Python AST; nâng cấp trình phân tích TypeScript/JS nhận diện typed arrow components (`React.FC`), theo dõi độ sâu ngoặc `{}` chính xác từng hàm/class (`Lstart-Lend`) và trích xuất tóm tắt phương thức trong class TS.
- **Công cụ ACI `tools/diff_impact.py` (`tk.py diff` & `tk.py search`):** Phân tích `git diff` theo khoảng hàm AST vừa chạm, tính bán kính tệp phụ thuộc ngược (*Blast Radius*), phát hiện bí mật lộ trên dòng `+`, và tìm chuỗi mã gắn kèm tên hàm bao quanh; tích hợp vào `repo_map(mode="diff"|"search")` giữ nguyên 5 công cụ MCP gọn nhẹ.
- **Bổ sung kỹ năng thứ 13 `super-quant-ml` + 2 script kiểm toán tất định (`0` phụ thuộc ngoài):**
  - `skills/super-quant-ml/scripts/ml_bundle_audit.py` (`tk.py bundle`): kiểm tra rò rỉ nhóm (`Group Overlap`), rò rỉ tương lai (`Walk-Forward`) trên CSV/JSONL và kiểm tra CRC32/SHA-256/secrets cho gói ZIP Colab.
  - `skills/super-ai-rag-eval/scripts/eval_gate.py`: chặn dữ liệu giả lập `mock` (`tokens=0`), tính Wilson 95% CI, Cohen's Kappa và Paired Bootstrap.
- **Nâng cấp chiều sâu 14 tài liệu chuyên sâu:** Bổ sung `langgraph-hitl-sse-and-unit-economics.md`, `electron-sqlite-abi-and-playwright-sniffer.md`, `feynman-study-and-lab-autograder.md`, `multi-member-file-ownership-and-pr-merge.md`, nâng cấp các tệp stub trong `thao-context-harness`, `thao-qa`, `super-backend-api`, và thêm lệnh `tk.py mem curate` dọn bàn giao cũ trùng lặp.

# 2.1.0 — 2026-11-28 (Phương án B `400/600` + Không gian Mẹ Đa Dự Án + Zero-Warning Strict Gate)
- Bổ sung `tools/workspace_hub.py` (`tk.py ws` & Umbrella `SessionStart` Hook) tổng hợp ký ức các dự án con khi mở thẳng `AI_Workspace`; nâng ngưỡng `400/600` dòng (hàm `<= 60` dòng) và xử lý sạch toàn bộ 28 cảnh báo `--strict`.

# 2.0.0 — 2026-11-28 (PageRank Repo-Map, Ký ức Phân tầng & Cổng Git `--changed`)
- Tái kiến trúc `repo_map.py`, `memory_store.py`, `check.py`, `doctor.py` và CLI 1 cửa `tk.py`.

# 1.0.0 — 2026-11-25 (Đại tu Tinh gọn & Đồ nghề Chạy thật)
- Tinh gọn 31 xuống 12 kỹ năng lõi thực chiến và xây dựng 5 đồ nghề Python 3.12 stdlib đầu tiên.
