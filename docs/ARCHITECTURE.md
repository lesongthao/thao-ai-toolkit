# Kiến trúc 2.4.0 — Thao AI Toolkit

```mermaid
flowchart LR
    CLI["CLI 1 cửa (tools/tk.py)"] --> WH["Workspace Hub (tools/workspace_hub.py)"]
    CLI --> DI["ACI Diff & Search (tools/diff_impact.py)"]
    CLI --> JN["3-Tier Janitor & Deadcode (tools/janitor.py)"]
    MCP["MCP 5 công cụ (tools/toolkit_mcp.py)"] --> RM["PageRank Repo-Map (tools/repo_map.py)"]
    MCP --> DI
    MCP --> MS["Tiered SQLite FTS5 (tools/memory_store.py)"]
    MCP --> CK["Git-Scoped Check (tools/check.py)"]
    CLI --> RM
    CLI --> MS
    CLI --> CK
    CLI --> UI["Commercial UI Presets & Audit (ui_slop_audit.py)"]
    CLI --> BDL["ML/Eval Gates (ml_bundle_audit.py / eval_gate.py)"]
    CLI --> DOC["Hooks & Env Doctor (tools/doctor.py)"]
    RM --> GF["Git Scanner (tools/git_files.py)"]
    CK --> GF
    WH --> GF
    DI --> GF
    JN --> GF
    HK["SessionStart Hook (tools/memory_hook.py)"] --> MS
```

## Cấu trúc mô-đun sâu (*Deep Modules*)
- `tools/tk.py`: Giao diện CLI duy nhất (`ws`, `map`, `outline`, `sym`, `diff`, `search`, `ui`, `clean`, `bundle`, `handoff`, `brief`, `mem`, `check`, `init`, `doctor`).
- `tools/janitor.py` & `tools/deadcode_scan.py`: Dọn rác 3 tầng (`cache`, `build`, `dormant`) kèm khóa chống xóa tệp Git tracked và bộ quét chỉ-đọc phát hiện module mồ côi, tệp vá tạm, gói cài thừa.
- `skills/super-frontend-ui/`: Chứa 4 CSS preset (`linear-dark.css`, `stripe-editorial.css`, `industrial-ops.css`, `showcase-concierge.css`) và `ui_slop_audit.py` chặn lỗi WCAG, dấu mùi AI và `!important`.
- `tools/diff_impact.py`: Phân tích tác động `git diff` theo ký hiệu AST, cảnh báo bí mật, tính *Blast Radius* và tìm mã gắn tên hàm.
- `tools/repo_graph.py` & `tools/repo_map.py`: Phân tích Python AST + `@router`/`@tool`, trình quét TypeScript nhận diện khoảng dòng & method class, xếp hạng PageRank.
- `tools/workspace_hub.py` & `tools/git_files.py`: Radar 20+ dự án con trong `AI_Workspace` và lọc tệp siêu tốc tôn trọng `.gitignore`.
- `tools/memory_db.py` & `tools/memory_store.py`: Bộ nhớ 3 tầng SQLite FTS5 kèm lệnh `curate` dọn bàn giao trùng lặp.
- `skills/` (**13 kỹ năng lõi**): Tổng `145` tài liệu chuyên sâu được lập chỉ mục tại `reference-index.json`.
