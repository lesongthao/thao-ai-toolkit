---
name: skills-router
description: Bộ điều phối trung tâm (Meta-Router) phân tuyến tác vụ thông minh cho hệ thống Thao AI Toolkit Enterprise. Tự động nhận diện ý định và định tuyến đến đúng Super Skill chuyên sâu theo quy tắc Progressive Disclosure.
---

# 🔀 Meta-Router — Bộ Điều Phối Kỹ Năng Hệ Thống (v2.0)

> **Mục tiêu:** Nhận diện nhanh ý định kỹ sư, kích hoạt đúng Super Skill chuyên ngành theo quy tắc Progressive Disclosure, bảo toàn ngữ cảnh và triệt tiêu hallucination. Tối ưu cho AI Thực chiến VinUni (Day 01–07) & Hệ thống Nhúng, IoT, Thị giác máy tính.

---

## 🧭 Ma Trận Định Tuyến Nhanh (Decision Tree & Khẩu Ngữ Thực Chiến)

| Lĩnh Vực & Khẩu Ngữ Kỹ Sư Hay Nói | Super Skill Kích Hoạt | Tài Liệu Tham Chiếu Trọng Tâm |
| :--- | :--- | :--- |
| **Agentic RAG, ReAct loop, Hybrid search RRF, BM25, ChromaDB, Context budget, trích dẫn nguồn, chống ảo giác (abstain), gọi tool** *(VinUni Day 03, 04, 06, 07)* | `super-ai-agentic-rag` | `references/hybrid-search-reranking.md`<br/>`references/react-loop-architecture.md` |
| **Đọc PDF nhiều trang, bóc tách bảng biểu, MarkItDown, MinerU, chuẩn bị dữ liệu RAG, trích xuất báo cáo thường niên** *(VinUni Day 06, 07)* | `super-office-docs` | `references/markitdown-pdf-pipeline.md` |
| **Quét chữ tiếng Việt (VietOCR), tạo giọng đọc AI (VieNeu-TTS 48kHz), thuyết minh đồ án, phụ đề tự động, chuẩn hóa Unicode NFC** | `super-media-factory-vietnam` | `references/vietocr-vieneu-tts.md` |
| **Tra cứu tài liệu sâu, nạp giáo trình NotebookLM, khảo sát thị trường, đọc bài thảo luận mạng xã hội (Agent-Reach)** | `super-research-intelligence` | `references/agent-reach-notebooklm.md` |
| **Quy trình 7 bước, OpenSpec, viết đề xuất (proposal), danh sách task, kiểm chứng Mom Test, 4 rủi ro Marty Cagan, PAIR/HAX** *(VinUni Day 02, 05)* | `super-sdlc-spec-gate` | `references/spec-driven-sdlc.md` |
| **Lỗi vòng lặp, sửa sai quá 3 lần, tự chẩn đoán, checkpoint Git, rollback an toàn, kiểm soát token** | `super-agent-harness` | `references/self-healing-loop.md` |
| **Nhúng, Vi điều khiển C/C++, FreeRTOS, STM32, ESP32, ngắt cứng (ISR), phân bổ RAM tĩnh, SPI, I2C, UART** | `super-embedded-firmware` | `references/freertos-task-synchronization.md` |
| **IoT, cảm biến telemetry, MQTT, OTA an toàn rollback 2-bank, lọc nhiễu Kalman, ThingsBoard, EMQX** | `super-iot-telemetry` | `references/sensor-telemetry-pipeline.md` |
| **Thị giác máy tính, OpenCV camera RTSP không trễ, YOLO detection, kiểm định ngoại quan sản phẩm khuyết tật** | `super-computer-vision` | `references/opencv-zero-latency-rtsp.md` |
| **Edge AI, lượng tử hóa INT8, xuất ONNX Runtime, tăng tốc TensorRT Jetson, TFLite Micro ESP32-S3** | `super-edge-ai-deployment` | `references/edge-ai-quantization.md` |
| **Kiểm thử tự động Playwright, giao diện Web Demo, Human-in-the-loop, bàn duyệt khiếu nại** *(VinUni Day 05)* | `thao-qa` & `thao-web-ui` | `references/evidence.md`<br/>`references/monitor-ui.md` |

---

## ⚡ Nguyên Tắc Hoạt Động (Invariants)

1. **Progressive Disclosure:** Router chỉ nạp file này vào bộ nhớ chính. Chỉ khi chọn được Super Skill mục tiêu, Agent mới nạp tiếp các file chuyên sâu trong thư mục `references/` của skill đó.
2. **Không Đoán Mò:** Nếu yêu cầu của người dùng mơ hồ hoặc đan xen nhiều mảng, Router sẽ phân tách thành luồng phối hợp (Multi-skill pipeline).
3. **Chốt Chặn Kiểm Chứng:** Mọi mã nguồn sinh ra bắt buộc phải có bước kiểm thử tương ứng (pytest/autograder hoặc syntax check).
