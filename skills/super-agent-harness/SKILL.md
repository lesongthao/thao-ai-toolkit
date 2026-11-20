---
name: super-agent-harness
description: "Kiểm soát vòng sửa lỗi tác tử, chẩn đoán căn nguyên 4 bước, quản lý ngân sách ngữ cảnh token, cầu dao ngắt lỗi, cắt gói review độc lập, dừng sửa an toàn và kỷ luật đầu ra trực diện."
---
# super-agent-harness

- Giữ hiện trạng khi bị chặn; không tự reset/clean hoặc gom thay đổi vào commit ngoài nhiệm vụ được giao.
- Giới hạn vòng và thời gian theo task; ghi kết quả có bằng chứng thật.
- **Cầu dao ngắt lỗi (*Circuit Breaker*):** Khi tác tử phụ lỗi kết nối lặp quá 2 lần hoặc quá thời gian chờ, hủy tiến trình treo, lưu log vào `.runs/` và chuyển quyền minh bạch thay vì coi workflow là xong.
- **Cắt gói review độc lập (*Context Slicer*):** Khi gửi mã nguồn cho Reviewer sandbox `read-only` (không có quyền đọc shell), đóng gói đúng các tệp theo nhóm logic/IO dưới ngưỡng ký tự quy định (`<= 32k` mỗi gói) qua Artifact.
- **Mốc Checkpoint & Tagging:** Mỗi khi hoàn tất kiểm chứng một phase/mốc lớn, lưu bằng chứng riêng và nhắc người vận hành chốt commit/tag đúng mốc trước khi chuyển pha mới.
- **Ghi nhận Token trung thực:** Chỉ ghi số liệu ước tính hoặc số liệu đo được kèm cách tiết kiệm ngữ cảnh; tuyệt đối không bịa số tổng khi thiếu bộ đếm.

## Tham khảo theo nhu cầu

- [Kỷ Luật Trực Diện & Loại Bỏ Văn Phong Lan Man (Output Discipline)](references/adhd-output-discipline.md)
- [Dừng sửa và bàn giao an toàn](references/checkpoint-resume.md)
- [Ngân sách ngữ cảnh và lượt chạy](references/context-budget-tracker.md)
- [Quy Trình Chẩn Đoán Lỗi 4 Bước & Sửa Đổi Tối Thiểu (Surgical Patching)](references/error-diagnosis-engine.md)
