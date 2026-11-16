---
name: skills-router
description: Bộ điều phối trung tâm (Meta-Router) phân tuyến tác vụ thông minh cho hệ thống Thao AI Toolkit Enterprise. Tự động nhận diện ý định và định tuyến đến đúng Super Skill chuyên sâu theo quy tắc Progressive Disclosure.
---

# 🔀 Meta-Router — Bộ Điều Phối Kỹ Năng Hệ Thống (v2.0)

> **Mục tiêu:** Nhận diện nhanh ý định kỹ sư (Intent Classification), kích hoạt đúng Super Skill chuyên ngành, bảo toàn cửa sổ ngữ cảnh (Context Window) và triệt tiêu hallucination.

---

## 🧭 Ma Trận Định Tuyến Nhanh (Decision Tree)

| Lĩnh vực / Từ khóa nhận diện | Super Skill Kích Hoạt | Cú pháp Slash |
| :--- | :--- | :--- |
| **Nhúng, Vi điều khiển, C/C++, FreeRTOS, ESP32, STM32, HAL, GPIO, SPI, I2C, UART, Ngắt (ISR), Tràn RAM/Stack** | `super-embedded-firmware` | `/super-embedded-firmware` |
| **IoT, Cảm biến, MQTT, CoAP, BLE, WebSockets, OTA, Telemetry, ThingsBoard, EMQX, Modbus** | `super-iot-telemetry` | `/super-iot-telemetry` |
| **Thị giác máy tính, OpenCV, YOLO, Camera RTSP, Bounding Box, Tracking, Phân tích khuyết tật ngoại quan** | `super-computer-vision` | `/super-computer-vision` |
| **Edge AI, Nén mô hình, Lượng tử hóa INT8, ONNX, TensorRT, TFLite Micro, Jetson Nano, K210, ESP32-S3 AI** | `super-edge-ai-deployment` | `/super-edge-ai-deployment` |
| **AI Agent, LLM, ReAct Loop, Tool Calling, Vector DB, RAG, ChromaDB, Embeddings, Prompt DSPy, Autograder** | `super-ai-agentic-rag` | `/super-ai-agentic-rag` |
| **Lỗi biên dịch lặp lại, Crash vòng lặp, Debug sâu, Tự chẩn đoán, Checkpoint, Rollback an toàn** | `super-agent-harness` | `/super-agent-harness` |
| **Bắt đầu tính năng mới, Quy trình 7 bước, OpenSpec, Viết PRD, Tiêu chuẩn kiến trúc, Không làm tắt** | `super-sdlc-spec-gate` | `/super-sdlc-spec-gate` |

---

## ⚡ Nguyên Tắc Hoạt Động (Invariants)

1. **Progressive Disclosure:** Router chỉ nạp file này vào bộ nhớ chính. Chỉ khi chọn được Super Skill mục tiêu, Agent mới nạp tiếp các file chuyên sâu trong thư mục `references/` của skill đó.
2. **Không Đoán Mò:** Nếu yêu cầu của người dùng mơ hồ hoặc đan xen nhiều mảng (ví dụ: vừa làm mạch IoT vừa train model AI), Router sẽ phân tách thành luồng phối hợp (Multi-skill pipeline).
3. **Chốt Chặn Kiểm Chứng:** Mọi mã nguồn sinh ra bắt buộc phải có bước kiểm thử tương ứng (C/C++ compile check hoặc pytest/autograder).
