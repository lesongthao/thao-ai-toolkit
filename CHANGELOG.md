# 0.5.0 — 2026-11-21
- Thêm Super Skill `super-creative-3d-game` và gói `creative` (cũng tích hợp vào `web`): quy trình 2 lượt chống đồ họa "đồ chơi" (Three.js PBR, hình khối hữu cơ `LatheGeometry`/`TubeGeometry`, `CanvasTexture` 0 KB asset ngoài, GLSL Shader, `InstancedMesh`), Game Feel 3 kênh phản hồi & Web Audio ngũ cung, tách lõi sáng tạo giữ nguyên Test Contract, HUD Flexbox chống chồng lấn `1280×640`, Bí Kíp Sandbox & Playwright Bounding-Box Overlap QA, kèm công cụ tự động `skills/super-creative-3d-game/scripts/game_craft_audit.py`.
- Nâng cấp `thao-qa` (`skills/thao-qa/scripts/preflight_check.py`): mở rộng kiểm tra giới hạn 300 dòng cho `.ts`/`.tsx`, cảnh báo/chặn tệp quá ngưỡng GitHub (`50 MB`/`100 MB`) và tệp lỗi tạm sót trong `docs/`, bổ sung chuẩn nghiệm thu đa khung hình & kiểm tra GitHub Public API.
- Nâng cấp `super-agent-harness`: bổ sung quy tắc cầu dao ngắt lỗi tác tử phụ (*Circuit Breaker*), cắt gói review `< 32k` ký tự cho sandbox `read-only`, chốt commit/tag theo phase và ghi nhận token trung thực.
- Cập nhật `reference-index.json` (149 tài liệu), bổ sung bộ kiểm thử `tests/test_game_craft_and_hygiene.py` và đồng bộ lên plugin `thao-vibe-coding` 0.5.0.

# 0.4.0 — 2026-11-18
- Thêm `super-markdown-docs` vào gói `core` xuyên suốt mọi dự án: khung phân tầng tài liệu `Diátaxis`, chuẩn `README.md` đa lĩnh vực, mẫu `PRD`/`ADR`/`Eval Card`, sơ đồ `Mermaid` (C4, Sequence, State, ERD) 0 lỗi cú pháp, bảng chân cắm phần cứng/API, toán học `KaTeX`, văn phong `Chấp Bút Vô Hình` kèm công cụ quét tự động `skills/super-markdown-docs/scripts/md_quality_check.py`.
- Tái kiến trúc & nâng cấp sâu `super-frontend-ui` và `thao-web-ui`: quy trình thiết kế 2 lượt chống `AI Slop`, hệ màu `OKLCH Clean Bright`, kiểm toán 45 quy tắc `Vercel Web Interface / WCAG 2.2 AA`, bảng điều khiển công nghiệp `ANSI/ISA-101 HMI` cho Nhúng/IoT/BMS/Ô tô, mẫu giao diện `AI/RAG Citation Drawer & Eval Scorecard`, lưới `Camera CV Bounding-Box Canvas` và làm đẹp `Streamlit/Gradio` kèm công cụ `skills/super-frontend-ui/scripts/ui_slop_audit.py`.
- Cập nhật `sources.json` ghi nhận 9 nguồn chuẩn quốc tế mới đã kiểm chứng giấy phép và mã băm phiên bản.

# 0.3.0 — 2026-11-18
- Thêm `super-ai-eval-observability` (pydantic-evals, hiệu chuẩn LLM Judge Cohen's Kappa & Rogan-Gladen, Paired Bootstrap, `pass@k`/`pass^k`, Slice Gate, Anti-Gaming Ratchet, OpenTelemetry/Langfuse) và mẫu giao dịch SQLite lũy đẳng trong `super-ai-agentic-rag`.
- Mở rộng chiều sâu thực chiến cho `super-embedded-firmware`, `super-iot-telemetry`, `super-edge-ai-deployment`: biên dịch & kiểm thử tự động `PlatformIO CLI / Unity / ESP-IDF v5`, điều khiển `PID anti-windup / PWM / FOC`, `Modbus RTU RS485 / ESP-NOW / NimBLE`, `MQTT mTLS + CBOR`, lọc sự kiện `Edge-to-Cloud` và làm sâu 6 tài liệu phần cứng/ô tô (SI, PDN/Thermal, EMI/EMC, CAN XL, UDS ISO-TP, PCB DRC).
- Khôi phục mô tả `description` giàu từ khóa định tuyến ngữ nghĩa cho toàn bộ nhóm `super-*` và `skills-router`.
- Thêm `skills/thao-qa/scripts/preflight_check.py` kiểm tra giới hạn 300 dòng, Type Hints, lệch mã băm `CRLF/LF` đa nền tảng và rò rỉ khóa bí mật; đồng bộ plugin toàn máy.

# 0.2.0 — 2026-11-17
Lõi dùng chung, profiles learn/work, packs chọn khi sync.
Sửa traversal/ghi đè ingest; thêm khóa và phục hồi lỗi ghi sync.
Workflow có checks, diff, scope và review JSON.
Bỏ tự reset/xóa Git, bịa dữ liệu báo cáo và tuyên bố chưa có bằng chứng.
Giữ references nâng cao với nhãn chưa kiểm chứng.
[Kết quả](docs/VALIDATION.md).
