# 📖 CẨM NANG VẬN HÀNH THAO-AI-TOOLKIT ENTERPRISE (v2.0)
<!-- Chủ sở hữu: Kỹ sư Lê Sông Thao (MSSV: 2A202603534) - Khóa 5 Level 3 VinUni & Vingroup -->

> [!IMPORTANT]
> Đây là cẩm nang chính thức hướng dẫn cách sử dụng toàn bộ hệ sinh thái **Super Skills** chuyên biệt cho các lĩnh vực: **AI / LLM, Hệ thống Nhúng (Embedded), IoT & Telemetry, Thị giác máy tính (Computer Vision), và Edge AI**.
> Hệ thống được đồng bộ 100% dùng chung giữa **Antigravity** và **OpenAI Codex CLI**.

---

## 🏛️ 1. CẤU TRÚC 5 TRỤ CỘT CHUẨN HÓA

```text
C:\Users\Thao\AI_Workspace\2_Toolkit/
├── 📁 skills/                 # Trụ cột 1: Các Super Skills & References chuyên sâu
├── 📁 memory/                 # Trụ cột 2: Second Brain (ADRs, Lessons Learned, Hardware Index)
├── 📁 tools/                  # Trụ cột 3: Bộ công cụ CLI tự động hóa (sync_skills, agent_exchange)
├── 📁 templates/              # Trụ cột 4: Khung dự án mẫu (ESP32-FreeRTOS, OpenCV-YOLO, Agent-RAG)
└── 📁 docs/                   # Trụ cột 5: Bản vẽ kiến trúc và cẩm nang vận hành
```

---

## 📋 2. BẢNG TRA CỨU NHANH SUPER SKILLS & LỆNH GỌI

| # | Tên Super Skill | Lĩnh vực Cốt lõi | Triggers (Từ khóa kích hoạt) |
|:---:|:---|:---|:---|
| 01 | `skills-router` | **Bộ điều phối trung tâm** | `route, dispatch, chọn skill, intent, phân tuyến` |
| 02 | `super-embedded-firmware` | **Nhúng, Vi điều khiển, C/C++** | `esp32, stm32, freertos, hal, ngắt, isr, gpio, spi, i2c, uart, tràn ram` |
| 03 | `super-iot-telemetry` | **IoT, Cảm biến, Telemetry** | `mqtt, coap, ble, ota, cảm biến, telemetry, thingsboard, emqx, modbus` |
| 04 | `super-computer-vision` | **Thị giác máy tính, OpenCV, YOLO** | `opencv, yolo, camera, rtsp, bounding box, tracking, khuyết tật, ngoại quan` |
| 05 | `super-edge-ai-deployment` | **Edge AI, Nén mô hình, TensorRT** | `lượng tử hóa, int8, onnx, tensorrt, jetson, k210, tflite micro, nén model` |
| 06 | `super-ai-agentic-rag` | **AI Agent, RAG, Tool Calling** | `agent, react loop, tool calling, rag, vector db, chromadb, autograder` |
| 07 | `super-agent-harness` | **Vòng lặp tự chẩn đoán & Sửa lỗi** | `harness, self-heal, tự sửa lỗi, checkpoint, rollback, context budget` |
| 08 | `super-sdlc-spec-gate` | **Quy trình 7 bước hướng đặc tả** | `sdlc, openspec, proposal, spec, tdd red green, checklist release` |

---

## ⚡ 3. CÁCH SỬ DỤNG TRONG THỰC TẾ

### 🔹 Cách 1: Để Meta-Router tự động phân tuyến (Dễ nhất)
Chỉ cần mở chat với Antigravity hoặc Codex và nêu yêu cầu:
> *"Tôi muốn viết firmware cho ESP32 đọc cảm biến gia tốc MPU6050 qua I2C, gửi dữ liệu lên MQTT Broker mỗi 100ms dùng FreeRTOS Queue. Hãy phân tuyến kỹ năng phù hợp."*
* `skills-router` sẽ tự động kích hoạt kết hợp `super-embedded-firmware` và `super-iot-telemetry`!

### 🔹 Cách 2: Gọi trực tiếp Super Skill chuyên ngành
* **Làm camera giám sát:**
  > `/super-computer-vision Hãy viết script OpenCV đọc camera RTSP đa luồng không bị delay và vẽ bounding box YOLOv8.`
* **Làm AI Agent gọi công cụ:**
  > `/super-ai-agentic-rag Hãy hoàn thiện Agent Loop với intent detection và chạy bộ autograder kiểm thử.`
* **Tự sửa lỗi khi code bị fail:**
  > `/super-agent-harness Mã nguồn đang bị lỗi tràn stack, hãy chẩn đoán và đưa ra bản vá tối thiểu.`

---

## 🔄 4. ĐỒNG BỘ HỆ THỐNG ĐA NỀN TẢNG (CLI)

Mỗi khi anh thêm hoặc chỉnh sửa bất kỳ skill nào trong thư mục `skills/`, chỉ cần chạy 1 lệnh duy nhất để cập nhật ngay lập tức cho cả Antigravity và Codex CLI:

```powershell
cd C:\Users\Thao\AI_Workspace\2_Toolkit
python -B tools/sync_skills.py --root . --target-dir .agents/skills --apply
python -B tools/sync_skills.py --root . --target-dir "C:\Users\Thao\.gemini\config\plugins\thao-vibe-coding\skills" --apply
```
*(Hệ thống sẽ tự động đồng bộ SHA-256 an toàn mà không làm mất cấu hình).*
