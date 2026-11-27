# Hướng dẫn sử dụng Thao AI Toolkit 2.4.0

## 1. Đồng bộ toàn cục cho Antigravity & Codex
1. Đồng bộ 13 kỹ năng lõi, cài hook `SessionStart` (hỗ trợ cả không gian mẹ `AI_Workspace`) và đăng ký MCP `toolkit-memory` 2.4:
   ```powershell
   python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp
   ```
2. Trong VS Code / Antigravity, bấm `Ctrl+Shift+P` → `Developer: Reload Window` để nạp bản mới nhất.

## 2. Quy trình hằng ngày qua CLI 1 cửa `tools/tk.py`
- **Mở thư mục tổng `AI_Workspace` & Rà soát rác ngầm 3 tầng:**
  ```powershell
  python -X utf8 -B 2_Toolkit/tools/tk.py ws --root .
  python -X utf8 -B 2_Toolkit/tools/tk.py clean --root .
  python -X utf8 -B 2_Toolkit/tools/tk.py brief --project .
  ```
- **Bước 1 — Đọc mã & Tìm kiếm không nổ ngữ cảnh:**
  ```powershell
  python -X utf8 -B tools/tk.py map --root ../du-an --focus "auth"
  python -X utf8 -B tools/tk.py outline --root ../du-an --file src/main.ts
  python -X utf8 -B tools/tk.py sym --root ../du-an --file src/main.ts --name AlertEngine
  python -X utf8 -B tools/tk.py search --root ../du-an --query "interrupt"
  ```
- **Bước 2 — Xem tác động sửa đổi, Cài UI Preset & Kiểm tra theo Git:**
  ```powershell
  python -X utf8 -B tools/tk.py diff --root ../du-an
  python -X utf8 -B tools/tk.py ui presets
  python -X utf8 -B tools/tk.py ui install --preset linear-dark --dest ../du-an/src/tokens.css --apply
  python -X utf8 -B tools/tk.py check --root ../du-an --changed
  ```
- **Bước 3 — Kiểm toán ML/Colab Bundle & Eval AI:**
  ```powershell
  python -X utf8 -B tools/tk.py bundle split --input data/manifest.csv --split-col split --group-col clip_id
  python -X utf8 -B tools/tk.py bundle bundle --target build.zip --workspace ../du-an
  python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py compare --run-a eval/r1.csv --run-b eval/r2.csv
  ```
- **Bước 4 — Dọn bàn giao & Chốt phiên:**
  ```powershell
  python -X utf8 -B tools/tk.py mem curate --project ../du-an --apply
  python -X utf8 -B tools/tk.py handoff --project ../du-an --summary "Xong PR" --next "Chạy benchmark"
  python -X utf8 -B tools/tk.py doctor --workspace ../du-an
  ```
- Chi tiết đồng bộ kỹ năng vào `.agents/skills` từng dự án xem tại [Đồng bộ](SYNC.md).
