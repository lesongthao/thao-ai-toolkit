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
| **Giai đoạn 1 & 2: Phân tích & Đặc tả** | `references/openspec-proposal-format.md` | Viết file `proposal.md` nêu rõ: Động lực, Tiêu chí nghiệm thu, Rủi ro, Giới hạn |
| **Giai đoạn 3 & 4: Kế hoạch triển khai** | `references/planning-with-files.md` | Chia nhỏ công việc thành các task độc lập dưới 300 dòng code trong thư mục `tasks/` |
| **Giai đoạn 5 & 6: Code & Kiểm thử** | `references/tdd-red-green-refactor.md` | Viết test trước -> Chạy test fail (Red) -> Viết code vừa đủ -> Chạy test pass (Green) |
| **Giai đoạn 7: Bàn giao & Đóng gói** | `references/clean-release-checklist.md` | Kiểm toán bảo mật, chặn secret `.env`, tài liệu hóa README và commit sạch sẽ |

---

## 🛡️ Bộ Quy Tắc Bất Biến (SDLC Invariants)

1. **Gatekeeping (Cổng kiểm soát):** Không bao giờ bắt đầu viết code khi chưa hoàn thành file đặc tả và kế hoạch được duyệt.
2. **Kích thước file < 300 dòng:** Bất kỳ file code nào vượt quá 300 dòng đều phải được tái cấu trúc (Refactor) tách nhỏ thành các module đơn nhiệm.
