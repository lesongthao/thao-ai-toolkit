# BẠCH THƯ KIẾN TRÚC HỆ THỐNG THAO AI TOOLKIT ENTERPRISE
**Phiên bản:** Enterprise 2.0 | **Tác giả:** Kỹ sư Lê Sông Thao (`lesongthao`)  
**Học vị & Dự án:** Kỹ sư Điện tử Tin học Công nghiệp K62 ĐH Giao thông Vận tải UTC | Khóa 5 Level 3 VinUni AI Thực chiến  
**Chứng chỉ kiểm định:** `audit.py` ĐẠT 27/27 Skills | 33/33 Unit Tests PASSED (0.38s) | SHA-256 Manifest Idempotent  

---

## 1. TỔNG QUAN KIẾN TRÚC 5 TẦNG (5-TIER LAYERED ARCHITECTURE)

Hệ thống được thiết kế theo mô hình phân tầng chặt chẽ (Strict Layered Architecture), tích hợp theo chiều dọc từ phần cứng vật lý tới mô hình trí tuệ nhân tạo quy mô lớn:

```
┌────────────────────────────────────────────────────────────────────────┐
│  TẦNG 5: QUY TRÌNH KỸ THUẬT & KIỂM CHỨNG HÌNH THỨC (SDLC & FORMAL QA)  │
│  - OpenSpec 7 giai đoạn | TLA+ Formal Verification | Audit Matrix      │
└───────────────────────────────────┬────────────────────────────────────┘
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│  TẦNG 4: ĐIỀU PHỐI ĐA TÁC TỬ & ĐỒ THỊ TRI THỨC (AGENTIC ORCHESTRATION) │
│  - Phối hợp Song Mã Codex-Antigravity | ReAct Loop | GraphRAG | MCP    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│  TẦNG 3: TRÍ TUỆ NHÂN TẠO & TÍNH TOÁN HIỆU NĂNG CAO (AI & HPC GPU CORE)│
│  - CUDA C++ | OpenAI Triton | TensorRT INT8 | Megatron-LM | BEV 3D     │
└───────────────────────────────────┬────────────────────────────────────┘
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│  TẦNG 2: HỆ ĐIỀU HÀNH NHÚNG & AI BIÊN (EDGE RUNTIME & EMBEDDED OS)    │
│  - Zephyr RTOS | FreeRTOS Preemptive | Embedded Linux | TFLite Micro   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│  TẦNG 1: PHẦN CỨNG VẬT LÝ & GIAO THỨC CÔNG NGHIỆP (HARDWARE & BUS)     │
│  - CAN Bus 2.0B / TWAI | AUTOSAR | SOME/IP | UDS | PCB SI 90-100 Ohm   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. NGUYÊN LÝ TIẾT LỘ LŨY TIẾN (PROGRESSIVE DISCLOSURE PATTERN)

### 2.1. Vấn Đề Của Các Bộ Prompt Đơn Khối (Flat Monolithic Prompts)
Các bộ toolkit thông thường trên thị trường nhồi nhét hàng ngàn dòng chỉ dẫn vào một tệp prompt duy nhất:
- **Tiêu tốn chi phí:** Mỗi yêu cầu nhỏ tiêu tốn từ 4.000 đến 12.000 tokens ngữ cảnh vô ích.
- **Hiện tượng đãng trí (Lost in the Middle):** Mô hình AI bị quá tải thông tin, dẫn tới việc bịa đặt logic (Hallucination) và bỏ qua các ràng buộc an toàn.

### 2.2. Giải Pháp Phân Tách Vi Mô Của Thao AI Toolkit
Hệ thống giải quyết bài toán trên bằng cấu trúc cây 3 cấp:
1. **Cấp 1 - Bộ Điều Phối Trung Tâm (`skills-router`):** 0 token dư thừa, nhận diện ý định và chuyển tiếp.
2. **Cấp 2 - Kỹ Năng Cốt Lõi (`SKILL.md`):** Dưới 45 dòng, chỉ chứa bảng định tuyến nghiệp vụ và các bất biến an toàn (Invariants).
3. **Cấp 3 - Cẩm Nang Vi Mô (`references/*.md`):** Đúng 125 tài liệu chuyên sâu, mỗi tệp từ 50 đến 120 dòng tập trung giải quyết đúng 1 vấn đề kỹ thuật duy nhất.

$$\text{Tỷ lệ tiết kiệm Token} = \frac{\text{Token Cẩm Nang Vi Mô (}\approx 500\text{)}}{\text{Token Prompt Đơn Khối (}\approx 10.000\text{)}} \times 100\% \approx 95\%$$

---

## 3. MÔ HÌNH SONG MÃ BẤT ĐỐI XỨNG (DUAL-ENGINE ORCHESTRATION)

Hệ thống tận dụng tối đa thế mạnh của hai nền tảng trí tuệ nhân tạo độc lập thông qua giao thức hoán đổi an toàn (`tools/agent_exchange.py`):

| Thuộc tính | OpenAI Codex CLI (Kiến Trúc Sư & Thẩm Định) | Google Antigravity (Kỹ Sư Triển Khai) |
| :--- | :--- | :--- |
| **Mô hình vận hành** | `gpt-6.1-sol` (Chế độ suy luận sâu `xhigh`) | `gemini-3.8-flash` (Tốc độ cao, hạn ngạch dồi dào) |
| **Trọng trách chính** | Đọc PRD, thiết kế giao diện API, lập kế hoạch `tasks/`, rà soát an ninh mã nguồn | Trực tiếp viết code, chạy lệnh terminal, debug, tối ưu nhân và đồng bộ tệp |
| **Quyền truy cập** | Read-Only đối với file hệ thống, tập trung vào lập luận kiến trúc | Đọc/Ghi có kiểm soát trong thư mục dự án, tuân thủ sandbox |
| **Cơ chế bàn giao** | Bàn giao thông qua artifact có cấu trúc (`tasks/*.md` $\rightarrow$ `HANDOVER.md`) | Báo cáo nhật ký chạy lệnh thực tế và bằng chứng kiểm thử |

---

## 4. CHI TIẾT CẤU TRÚC PHÂN CẤP 27 SKILLS & 125 REFERENCES

### Nhóm A: Trí Tuệ Nhân Tạo & Học Máy Chuyên Sâu (42 References)
- **`super-ai-agentic-rag` (16 refs):** ReAct Loop, Hybrid RRF, Structured Output, GraphRAG KùzuDB, VLM Set-of-Mark SoM, Model Context Protocol (MCP), DPO Alignment, Reflexion LATS, Mamba SSM tuyến tính O(N) & Mixture of Experts (MoE).
- **`super-computer-vision` (11 refs):** Threaded Video Grabber, ByteTrack, Nhận diện biển số LPR đồ án 9.6, LiDAR 3D EKF Fusion, ORB-SLAM3, 3D Gaussian Splatting, Bird's Eye View (BEVFormer).
- **`super-edge-ai-deployment` (15 refs):** XGBoost/LightGBM Optuna, Data Drift KS-Test & MLflow Registry, PyTorch DataLoader pin_memory & AMP mixed precision, Focal Loss & CosineAnnealingLR, Xuất ONNX/TFLite, INT8 PTQ Calibration, TensorRT Engine C++, CUDA C++ Tiled Kernel, Megatron-LM ZeRO-3, Triton Block-level, ONNX GraphSurgeon.

### Nhóm B: Kỹ Thuật Nhúng, Phần Cứng & Mạng Ô Tô (38 References)
- **`super-embedded-firmware` (24 refs):** Ghép nối ESP32/Arduino, FreeRTOS IPC, TWAI CAN Bus 2.0B xe VinFast, Kalman 1D, Deep Sleep, Ringbuffer UART, PCB 4 lớp, CISPR 25 EMI/EMC, Buck SMPS/LDO, AUTOSAR Classic/Adaptive, Automotive Ethernet 100BASE-T1, SOME/IP, UDS ISO 14229, ARM Cortex-M NVIC/HardFault, Embedded Linux Driver, RISC-V RVV NPU, Zephyr RTOS, TrustZone-M Secure Boot, Signal Integrity 90/100 Ohm, PDN Thermal Vias, Quản lý pin BMS đo SoC/SoH VinFast, FPGA Verilog FSM, Embedded Rust no_std memory-safe, CAN XL 20 Mbps & FlexRay, Audio DSP FFT & NVH rung động.
- **`super-iot-telemetry` (6 refs):** MQTT tự phục hồi, LittleFS Offline-First, OTA Dual-bank Rollback-safe, ThingsBoard/EMQX JSON, LoRaWAN Class A/B/C ADR, OPC UA Industrial PubSub.
- **`super-database-data` (8 refs):** PostgreSQL Prisma, SQLite WAL đa luồng, ChromaDB tuning, pgvector HNSW m/ef_construction, Apache Kafka & Flink Exactly-Once, Apache Airflow DAGs ETL, DuckDB in-memory OLAP Parquet, MinIO/S3 Presigned URLs.

### Nhóm C: Hạ Tầng DevOps, Mạng & Bảo Mật Doanh Nghiệp (45 References)
- **`super-sdlc-spec-gate` (10 refs):** OpenSpec Proposal, Kiểm chứng hình thức TLA+ Safety/Liveness, Docker Multi-stage < 90MB, Docker Compose Stack, NVIDIA Container Toolkit GPU passthrough, Kubernetes Pods/Services/Ingress/Helm, CI/CD GitHub Actions Pipeline, Prometheus & Grafana TSDB, k6/Locust Load Testing 10.000 CCU, Trivy Container CVE Scanning.
- **`super-backend-api` (8 refs):** FastAPI Clean Architecture, Pydantic v2 schemas, JWT OAuth2 RBAC, WebSockets, Nginx Reverse Proxy & SSL Let's Encrypt, gRPC & Protocol Buffers HTTP/2, OWASP Top 10 API Security & Rate Limiting, HashiCorp Vault Secrets Management.
- **`super-agent-harness` (4 refs):** Checkpoint rollback $\le 3$ vòng lặp, quản lý ngân sách Context Window, giao tiếp tối ưu nhận thức, kiểm chứng trước khi nghiệm thu.
- **`super-office-docs` (3 refs):** MarkItDown parser, MinerU trích xuất bảng PDF, OpenPyXL tự động hóa.
- **`super-personal-tutor` (3 refs):** Phương pháp Feynman, Second Brain Obsidian Graph, Anki Spaced Repetition.
- **`super-frontend-ui` (2 refs):** Design System OKLCH High-Contrast, Dashboard Camera Grid.
- **`super-media-factory-vietnam` (2 refs):** Nhận diện chữ tiếng Việt có dấu VietOCR > 98%, VieNeu-TTS.
- **Nhóm bổ trợ chuyên biệt (13 refs):** Mobile App, Humanized Writing (Zero AI Footprint), Research, Smart Finance, Life Automation và 8 kỹ năng nền tảng `thao-*`.

---

## 5. HỆ THỐNG KIỂM TOÁN & ĐỒNG BỘ ĐÃ ĐƯỢC CHỨNG MINH (VERIFIED METRICS)

Mọi tuyên bố kỹ thuật đều được bảo chứng bằng công cụ tự động, không dựa trên đánh giá cảm tính:

```powershell
# 1. Kiểm toán toàn vẹn cấu trúc và liên kết Markdown (27/27 ĐẠT)
python -B tools/audit.py --root .

# 2. Kiểm thử tự động bảo mật, hoán đổi agent và sandbox (33/33 PASSED trong 0.38s)
python -B -m unittest discover -s tests -v

# 3. Đồng bộ 3 chiều an toàn qua mã băm SHA-256 (Không ghi đè mù quáng)
python -B tools/sync_skills.py --root . --target-dir .agents/skills --apply
```

### Tiêu Chuẩn Nghiệm Thu Bất Biến (Non-Negotiable Invariants)
1. **Giới hạn tệp:** Không tệp mã nguồn nào được vượt quá 300 dòng.
2. **Type-Safety tuyệt đối:** 100% mã nguồn Python có Type Hints đầy đủ.
3. **An toàn dữ liệu:** Nghiêm cấm ghi cứng thông tin bí mật (API Keys / Passwords); nạp qua `.env` được bảo vệ bởi `.gitignore`.
4. **Không nợ kỹ thuật:** Mã nguồn luôn đi kèm kiểm thử đơn vị tự động chứng minh hành vi trước khi bàn giao.
