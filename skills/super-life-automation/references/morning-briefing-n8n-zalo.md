# Hướng Dẫn Tự Động Hóa Morning Briefing & Quản Lý Cuộc Sống

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [googleworkspace/cli](https://github.com/googleworkspace/cli) · [enescingoz/awesome-n8n-templates](https://github.com/enescingoz/awesome-n8n-templates) · [PhucMPham/zalo-agent-cli](https://github.com/PhucMPham/zalo-agent-cli)  
> Mục tiêu: Thiết lập hệ thống thư ký cá nhân ảo hoạt động tự động 24/7

## 1. Mẫu Báo Cáo Buổi Sáng Chuẩn Mực (Morning Briefing)
Mỗi 7h00 sáng, trợ lý AI gửi bản tin ngắn gọn theo cấu trúc sau:

```text
🌅 CHÀO BUỔI SÁNG ANH THAO! (Thứ Hai, 16/11/2026)
---------------------------------------------
🌤️ Thời tiết Hà Nội: 24°C, trời mát, không mưa (thuận lợi cho chạy bộ).

📌 3 VIỆC QUAN TRỌNG NHẤT HÔM NAY:
1. [09:00 - 11:00] Hoàn thành bài Lab Day 03 Vinassistant.
2. [14:30] Họp trao đổi đồ án với nhóm.
3. [20:00] Ôn 20 từ vựng tiếng Anh mới.

📅 CÁC SỰ KIỆN TRONG LỊCH:
- 12:00: Ăn trưa cùng đồng nghiệp.
- 17:30: Tập thể thao 45 phút.

💡 Lời nhắn tích cực: "Hành trình vạn dặm bắt đầu từ một bước chân nhỏ."
```

## 2. Chiến Lược Hộp Thư Sạch (Zero-Inbox Framework)
- **Quy tắc 2 phút:** Email nào đọc và trả lời được dưới 2 phút $\to$ xử lý ngay lập tức.
- **Phân loại 3 nhãn tự động:**
  - `Action Required`: Thư cần trả lời hoặc thực thi.
  - `Waiting For`: Thư đang chờ phản hồi từ người khác.
  - `Reference/Archive`: Thư xác nhận, hóa đơn, tài liệu lưu trữ.
- **Ủy quyền cho AI:** Tự động lọc bỏ các bản tin spam (Newsletter) không đọc trong 30 ngày.

## 3. Quy Trình Nhắc Việc Thông Minh
Sử dụng n8n hoặc webhook gửi tin nhắn tự động:
- Nhắc uống nước sau mỗi 90 phút tập trung làm việc.
- Nhắc tắt màn hình máy tính trước khi đi ngủ 30 phút để bảo vệ giấc ngủ sâu.
