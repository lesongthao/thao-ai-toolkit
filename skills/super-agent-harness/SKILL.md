---
name: super-agent-harness
description: "Kiểm soát vòng sửa lỗi tác tử, chẩn đoán căn nguyên 4 bước, quản lý ngân sách ngữ cảnh token, dừng sửa an toàn và kỷ luật đầu ra trực diện."
---
# super-agent-harness

- Giữ hiện trạng khi bị chặn; không tự reset/clean hoặc gom thay đổi vào commit.
- Giới hạn vòng và thời gian theo task; ghi kết quả có bằng chứng.

## Tham khảo theo nhu cầu

- [Kỷ Luật Trực Diện & Loại Bỏ Văn Phong Lan Man (Output Discipline)](references/adhd-output-discipline.md)
- [Dừng sửa và bàn giao an toàn](references/checkpoint-resume.md)
- [Ngân sách ngữ cảnh và lượt chạy](references/context-budget-tracker.md)
- [Quy Trình Chẩn Đoán Lỗi 4 Bước & Sửa Đổi Tối Thiểu (Surgical Patching)](references/error-diagnosis-engine.md)
