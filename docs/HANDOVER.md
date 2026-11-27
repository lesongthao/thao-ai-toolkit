# Bàn giao hiện tại (2.4.0) và lịch sử

## Bàn giao 2.4.0 — 28/11/2026
- **Mục tiêu:** Bổ sung bộ công cụ dọn rác và phát hiện đồ thừa 3 tầng (`tools/janitor.py` + `tools/deadcode_scan.py` qua lệnh `tk.py clean`) có khóa bảo vệ `git ls-files` chống xóa nhầm mã nguồn, đồng thời giải phóng thư mục bản dựng nặng `out/` theo yêu cầu.
- **Tài liệu liên quan:** [Đặc tả 2.4.0](PRD.md), [Kiến trúc 2.4.0](ARCHITECTURE.md), [Hướng dẫn 2.4.0](USER_GUIDE.md), [Kiểm chứng 2.4.0](VALIDATION.md).

---

## Lịch sử trước đó
- **2.3.0 (28/11/2026):** Hệ thống UI chuẩn thương mại Anti-Slop, 3 CSS Presets & `tk.py ui`.
- **2.2.0 (28/11/2026):** Công cụ ACI `diff`/`search`, Deep TS/FastAPI parser, `super-quant-ml` & `eval_gate.py`.
- **2.1.0 (28/11/2026):** Chuẩn `400/600`, Umbrella `AI_Workspace` Hub và cổng `--strict` sạch `0` cảnh báo.
- **2.0.0 (28/11/2026):** PageRank Repo-Map, Tiered Memory, Git `--changed`, Hooks Doctor và CLI `tk.py`.
- **1.0.0 (25/11/2026):** Tinh gọn 31 skill xuống 12 kỹ năng lõi và 5 công cụ stdlib.
