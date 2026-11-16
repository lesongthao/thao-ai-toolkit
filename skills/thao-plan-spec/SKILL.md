---
name: thao-plan-spec
description: "Làm rõ yêu cầu, đặc tả hành vi và chia nhiệm vụ trước thay đổi nhiều bước; dùng khi bắt đầu tính năng hoặc cần bàn giao thiết kế."
---

# Đặc tả có thể nghiệm thu

Đọc yêu cầu hiện tại, quy tắc dự án và phần code liên quan. Tận dụng thông tin đã có; chỉ hỏi khi câu trả lời ảnh hưởng đáng kể đến thiết kế.

1. Ghi người sử dụng, hành động mong muốn, đầu vào và kết quả quan sát được.
2. Xác định giả định, phạm vi lần này và quyết định còn mở. Phân biệt dữ liệu mô phỏng với chức năng thực.
3. Với API, ghi request/response, trạng thái lỗi, quyền và cách xử lý lặp yêu cầu; xem [hợp đồng ví dụ](references/acceptance.md).
4. Chia thành nhiệm vụ nhỏ với tệp được sửa, tiêu chí nghiệm thu và lệnh kiểm tra. Tôn trọng vai trò Codex thiết kế, Antigravity triển khai nếu người dùng chọn.
5. Đối với việc nhỏ, giữ kế hoạch trong cuộc trao đổi; đối với dự án, cập nhật PRD và ARCHITECTURE theo cấu trúc đã có.

Không cài framework, tạo mô hình đa agent hoặc mở rộng hạ tầng chỉ vì tài liệu mẫu nhắc đến chúng.
Kế hoạch chưa phải bằng chứng chương trình đã hoạt động.
