# Kiến trúc 1.0.0 — Thao AI Toolkit

```text
2_Toolkit/
├── skills/           # 12 kỹ năng lõi (SKILL.md + 135 references + 4 audit scripts)
├── packs.json        # 5 gói: core, web, ai, embedded, devops
├── tools/            # Bộ đồ nghề thuần Python 3.12 stdlib
│   ├── memory_store.py    # SQLite WAL + FTS5 BM25 (~/.thao-toolkit/memory.db)
│   ├── repo_map.py        # AST Repo-Map & trích hàm giảm 70-90% token
│   ├── check.py           # Kiểm tra tổng hợp 1 lệnh
│   ├── init_project.py    # Tạo khung dự án chuẩn
│   ├── memory_hook.py     # Hook SessionStart tự nạp ký ức đầu phiên
│   ├── toolkit_mcp.py     # MCP Stdio Server nội bộ 5 công cụ
│   └── audit.py / sync_skills.py / sync_vibe_plugin.py / doctor.py
└── tests/            # Kiểm thử hồi quy unittest toàn bộ công cụ
```

## Nguyên tắc thiết kế
- **Không phụ thuộc ngoài (`dependencies = []`):** chạy trực tiếp trên Python 3.12+, không `.venv`.
- **Không gọi LLM ngoài trong đồ nghề:** hook và MCP server đều chạy cục bộ `< 20ms`, không đốt thêm credit/token.
- **Bảo mật dữ liệu:** từ chối đọc `.env`/`auth.json`/symlink trong `repo_map` và chặn lưu token/private key trong `memory_store`.
