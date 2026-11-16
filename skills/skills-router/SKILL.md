---
name: skills-router
description: Bộ điều phối trung tâm (Meta-Router) phân tuyến tác vụ thông minh cho hệ thống Thao AI Toolkit Enterprise. Tự động nhận diện ý định và định tuyến đến đúng Super Skill chuyên sâu theo quy tắc Progressive Disclosure.
---

# 🔀 Meta-Router — Bộ Điều Phối Kỹ Năng Hệ Thống (v4.0 - Enterprise Edition)

> **Mục tiêu:** Nhận diện nhanh ý định người dùng (Công việc kỹ thuật, Fullstack Web/App, & Đời sống cá nhân), kích hoạt đúng Super Skill chuyên ngành theo quy tắc Progressive Disclosure, bảo toàn ngữ cảnh và triệt tiêu hallucination.

---

## 🧭 Ma Trận Định Tuyến Nhanh (Decision Tree & Khẩu Ngữ Toàn Diện)

| Lĩnh Vực & Khẩu Ngữ Thường Gặp | Super Skill Kích Hoạt | Tài Liệu Tham Chiếu Trọng Tâm |
| :--- | :--- | :--- |
| **Thiết kế giao diện web, Anti-Slop, hệ màu OKLCH, Tailwind CSS v4, React 19, Shadcn UI, View Transitions** | `super-frontend-ui` | `references/anti-slop-design-system.md` |
| **Xây dựng API Backend, FastAPI Python 3.12, NestJS, Pydantic v2 schemas, OpenAPI 3.1, xác thực JWT, RBAC** | `super-backend-api` | `references/fastapi-enterprise-architecture.md` |
| **Phát triển app di động iOS/Android, Expo SDK 52+, React Native, Flutter Riverpod 3, Offline-First SQLite, Push Noti** | `super-mobile-app` | `references/cross-platform-mobile-architecture.md` |
| **Thiết kế cơ sở dữ liệu, PostgreSQL 16+, Supabase RLS, Prisma ORM, pgvector search, hàng đợi Redis BullMQ** | `super-database-data` | `references/postgresql-prisma-bullmq.md` |
| **Agentic RAG, ReAct loop, Hybrid search RRF, BM25, ChromaDB, Context budget, trích dẫn nguồn, chống ảo giác (abstain)** | `super-ai-agentic-rag` | `references/hybrid-search-reranking.md`<br/>`references/react-loop-architecture.md` |
| **Đọc PDF nhiều trang, bóc tách bảng biểu, MarkItDown, MinerU, chuẩn bị dữ liệu RAG, trích xuất báo cáo thường niên** | `super-office-docs` | `references/markitdown-pdf-pipeline.md` |
| **Tra cứu tài liệu sâu, nạp giáo trình NotebookLM, khảo sát thị trường, đọc bài thảo luận mạng xã hội (Agent-Reach)** | `super-research-intelligence` | `references/agent-reach-notebooklm.md` |
| **Gia sư 1-kèm-1, phương pháp Feynman, luyện giao tiếp tiếng Anh, tóm tắt sách, ghi chú Second Brain, lộ trình tự học** | `super-personal-tutor` | `references/feynman-learning-second-brain.md` |
| **Tóm tắt buổi sáng, lịch Google, hộp thư sạch (Zero-Inbox Gmail), nhắc việc Zalo/Telegram, theo dõi thói quen** | `super-life-automation` | `references/morning-briefing-n8n-zalo.md` |
| **Quét hóa đơn chi tiêu vào Excel (VietOCR), bot theo dõi giá săn deal công nghệ/vé máy bay, soi hợp đồng thuê nhà** | `super-smart-finance` | `references/invoice-scanner-deal-tracker.md` |
| **Khử giọng văn robot sáo rỗng, viết email lịch thiệp, thư cảm ơn, bài đăng Facebook/LinkedIn, luyện đàm phán/phỏng vấn** | `super-humanized-writing` | `references/anti-ai-voice-and-persuasion.md` |
| **Làm video ngắn TikTok/Shorts, podcast Lofi thư giãn, tạo giọng đọc VieNeu-TTS 48kHz, phụ đề ASS karaoke** | `super-media-factory-vietnam` | `references/viral-shorts-lofi-podcast.md`<br/>`references/vietocr-vieneu-tts.md` |
| **Quy trình 7 bước, OpenSpec, viết đề xuất (proposal), danh sách task, kiểm chứng Mom Test, 4 rủi ro Marty Cagan, PAIR/HAX** | `super-sdlc-spec-gate` | `references/spec-driven-sdlc.md` |
| **Lỗi vòng lặp, sửa sai quá 3 lần, tự chẩn đoán, checkpoint Git, rollback an toàn, kiểm soát token** | `super-agent-harness` | `references/self-healing-loop.md` |
| **Nhúng, Vi điều khiển C/C++, FreeRTOS, STM32, ESP32, ngắt cứng (ISR), phân bổ RAM tĩnh, SPI, I2C, UART** | `super-embedded-firmware` | `references/freertos-task-synchronization.md` |
| **IoT, cảm biến telemetry, MQTT, OTA an toàn rollback 2-bank, lọc nhiễu Kalman, ThingsBoard, EMQX** | `super-iot-telemetry` | `references/sensor-telemetry-pipeline.md` |
| **Thị giác máy tính, OpenCV camera RTSP không trễ, YOLO detection, kiểm định ngoại quan sản phẩm khuyết tật** | `super-computer-vision` | `references/opencv-zero-latency-rtsp.md` |
| **Edge AI, lượng tử hóa INT8, xuất ONNX Runtime, tăng tốc TensorRT Jetson, TFLite Micro ESP32-S3** | `super-edge-ai-deployment` | `references/edge-ai-quantization.md` |
| **Kiểm thử tự động Playwright, giao diện Web Demo, Human-in-the-loop, bàn duyệt khiếu nại** | `thao-qa` & `thao-web-ui` | `references/evidence.md`<br/>`references/monitor-ui.md` |

---

## ⚡ Nguyên Tắc Hoạt Động (Invariants)

1. **Progressive Disclosure:** Router chỉ nạp file này vào bộ nhớ chính. Chỉ khi chọn được Super Skill mục tiêu, Agent mới nạp tiếp các file chuyên sâu trong thư mục `references/` của skill đó.
2. **Không Đoán Mò:** Nếu yêu cầu của người dùng mơ hồ hoặc đan xen nhiều mảng, Router sẽ phân tách thành luồng phối hợp (Multi-skill pipeline).
3. **Chốt Chặn Kiểm Chứng:** Mọi hành động sửa đổi quan trọng đều tuân thủ quy tắc "1 OK" và kiểm tra an toàn trước khi báo xong.
