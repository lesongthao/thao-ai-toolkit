# 1.0.0 — 2026-11-25 (Đại tu Tinh gọn & Đồ nghề Chạy thật)
- **Tinh gọn từ 31 xuống đúng 12 kỹ năng lõi thực chiến** across 5 gói (`core`, `web`, `ai`, `embedded`, `devops`), hợp nhất toàn bộ nhóm trùng vai (`thao-context-harness`, `thao-qa`, `super-backend-api`, `super-frontend-ui`, `super-ai-rag-eval`, `super-cv-edge-ai`, `super-sdlc-devops`) giữ nguyên 135 tài liệu chuyên sâu và xóa hẳn 9 skill ngách/vỏ mỏng cùng rác tĩnh cũ (`memory/`, `examples/`, `templates/`).
- **Thêm 5 công cụ thực chiến thuần Python 3.12 stdlib (0 phụ thuộc ngoài):**
  - `tools/memory_store.py`: Bộ nhớ dự án SQLite WAL + FTS5 BM25 hỗ trợ tiếng Việt và chặn rò rỉ khóa bí mật.
  - `tools/repo_map.py`: Bản đồ ký hiệu AST Repo-Map (`map`, `symbol`, `pack`) giảm 70–90% token đọc mã.
  - `tools/check.py`: Cổng kiểm tra tổng hợp 1 lệnh (dòng code `300/500`, Type Hints, secrets, CRLF/LF, UI Slop/A11y, Markdown/Mermaid, Game 3D).
  - `tools/init_project.py`: Khởi tạo khung dự án chuẩn `python-cli`, `fastapi-api`, `web-ui`, `esp32-iot`.
  - `tools/memory_hook.py` & `tools/toolkit_mcp.py`: Hook `SessionStart` tự nạp ngữ cảnh đầu phiên + MCP Server `toolkit-memory` chạy nội bộ `< 20ms`.
- Nâng cấp `tools/sync_vibe_plugin.py` hỗ trợ đồng bộ plugin kèm `hooks.json` và `--with-mcp` cho cả `agy` và `codex`.

# 0.5.0 — 2026-11-21
- Thêm Super Skill `super-creative-3d-game` và gói `creative` (cũng tích hợp vào `web`): quy trình 2 lượt chống đồ họa "đồ chơi" (Three.js PBR, hình khối hữu cơ `LatheGeometry`/`TubeGeometry`, `CanvasTexture` 0 KB asset ngoài, GLSL Shader, `InstancedMesh`), Game Feel 3 kênh phản hồi & Web Audio ngũ cung, tách lõi sáng tạo giữ nguyên Test Contract, HUD Flexbox chống chồng lấn `1280×640`, Bí Kíp Sandbox & Playwright Bounding-Box Overlap QA, kèm công cụ tự động `skills/super-creative-3d-game/scripts/game_craft_audit.py`.
- Nâng cấp `thao-qa` (`skills/thao-qa/scripts/preflight_check.py`): mở rộng kiểm tra giới hạn dòng cho `.ts`/`.tsx`, cảnh báo/chặn tệp quá ngưỡng GitHub (`50 MB`/`100 MB`) và tệp lỗi tạm sót trong `docs/`, bổ sung chuẩn nghiệm thu đa khung hình & kiểm tra GitHub Public API.

# 0.4.0 — 2026-11-18
- Thêm `super-markdown-docs` (`md_quality_check.py`) vào gói `core`, tái kiến trúc `super-frontend-ui` (`ui_slop_audit.py`), cập nhật `sources.json`.

# 0.3.0 — 2026-11-18
- Thêm `super-ai-eval-observability`, mở rộng chiều sâu `super-embedded-firmware`, `super-iot-telemetry`, `super-edge-ai-deployment`.

# 0.2.0 — 2026-11-17
- Lõi dùng chung, profiles learn/work, sync có manifest và khóa tệp, kiểm toán `audit.py`.
