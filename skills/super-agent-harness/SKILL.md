---
name: super-agent-harness
description: Kỹ thuật kiểm soát vòng lặp tự sửa lỗi (Self-Healing Loop) và chẩn đoán sự cố cho Agent. Tự động lưu checkpoint, rollback an toàn khi sửa sai quá 3 lần, kiểm soát ngân sách token và tối ưu đầu ra trực diện.
---

# 🛡️ Super Skill: Agent Harness & Self-Healing (v2.0)

> **Mục tiêu:** Giữ kỷ luật tuyệt đối cho Agent, ngăn chặn tình trạng AI "rối loạn" và sửa code mù quáng khi gặp lỗi biên dịch hoặc test fail.

---

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Tình huống Gặp phải | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **Gặp lỗi lặp đi lặp lại** | `references/error-diagnosis-engine.md` | Dừng lại, phân loại lỗi (Syntax, Runtime, Dependency), lập giả thuyết sửa tối thiểu |
| **Chuẩn bị thay đổi code lớn** | `references/checkpoint-resume.md` | Tạo checkpoint Git an toàn, cơ chế rollback về điểm sạch nếu fail >= 3 lần |
| **Phiên làm việc quá dài** | `references/context-budget-tracker.md` | Tóm tắt bộ nhớ, cắt bỏ log rác, khôi phục sự thông minh của mô hình |
| **Đầu ra lan man, thừa thãi** | `references/adhd-output-discipline.md` | Ép định dạng câu trả lời súc tích, trực diện vào giải pháp, loại bỏ từ sáo rỗng |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Harness Invariants)

1. **Quy tắc "Ba lần là dừng" (Rule of Three):** Nếu agent cố gắng sửa một lỗi mà bị fail 3 lần liên tiếp, agent BẮT BUỘC phải dừng lại, rollback mã nguồn về trạng thái ban đầu, và báo cáo nguyên nhân cốt lõi cho kỹ sư thay vì tiếp tục sửa bừa bãi.
2. **Sửa đổi tối thiểu (Minimal Surgical Patch):** Chỉ sửa đúng dòng gây lỗi, không viết lại cả file lớn làm mất cấu trúc và logic cũ.
