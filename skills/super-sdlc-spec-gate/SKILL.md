---
name: super-sdlc-spec-gate
description: Quy trình phát triển phần mềm và hệ thống hướng đặc tả 7 giai đoạn (Spec-Driven SDLC). Không làm tắt, chuyển phase dựa trên bằng chứng log, OpenSpec proposal, Type-Safety nghiêm ngặt và TDD Red-Green-Refactor.
---

# 📐 Super Skill: Spec-Driven SDLC & Quality Gates (v2.0)

> **Mục tiêu:** Kỷ luật công nghệ phần mềm cấp Senior/Lead: Mọi tính năng đều phải có bản thiết kế (Spec) trước khi gõ dòng code đầu tiên. Không bao giờ để lại nợ kỹ thuật (Zero Technical Debt).

---

## 🧭 Quy Trình 7 Giai Đoạn Chuẩn Hóa

```mermaid
graph LR
    P1["1. Brainstorm & Yêu cầu"] --> P2["2. OpenSpec Proposal"]
    P2 --> P3["3. Kiến trúc & Sơ đồ"]
    P3 --> P4["4. Kế hoạch (tasks/)"]
    P4 --> P5["5. TDD & Code"]
    P5 --> P6["6. Kiểm định Visual QA"]
    P6 --> P7["7. Release & Lesson"]
```

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Giai đoạn SDLC | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **Phát triển định hướng đặc tả OpenSpec** | `references/openspec-specification-driven-development.md` | Bản đề xuất Proposal, Design Spec, Ma trận kiểm thử tình huống biên và nghiệm thu |
| **Kiểm chứng hình thức & Mô hình TLA+** | `references/formal-verification-and-tla-plus.md` | Chứng minh toán học đặc tính Safety & Liveness, triệt tiêu Deadlock hệ thống xe tự hành |
| **Đóng gói Docker Multi-Stage tối ưu** | `references/docker-containerization-multi-stage.md` | Tách biệt Build/Runtime, tối ưu hóa kích thước image < 90MB, non-root user an toàn |
| **Điều phối cụm dịch vụ Docker Compose** | `references/docker-compose-production-stack.md` | Phối hợp FastAPI + Postgres pgvector + Redis + ChromaDB, mạng bridge nội bộ, Healthcheck |
| **Cấu hình GPU Passthrough NVIDIA Docker** | `references/nvidia-docker-gpu-passthrough.md` | NVIDIA Container Toolkit, GPU reservation, cấu hình shm-size cho PyTorch & TensorRT |

---

## 🛡️ Bộ Quy Tắc Bất Biến (SDLC Invariants)

1. **Gatekeeping (Cổng kiểm soát):** Không bao giờ bắt đầu viết code khi chưa hoàn thành file đặc tả và kế hoạch được duyệt.
2. **Kích thước file < 300 dòng:** Bất kỳ file code nào vượt quá 300 dòng đều phải được tái cấu trúc (Refactor) tách nhỏ thành các module đơn nhiệm.
