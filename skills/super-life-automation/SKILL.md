---
name: super-life-automation
description: Trợ lý tự động hóa sinh hoạt cá nhân: tóm tắt lịch trình buổi sáng (Google Calendar), hộp thư sạch (Zero-Inbox Gmail), nhắc việc Zalo/Telegram và theo dõi thói quen tốt.
---

# Super Skill: Life Automation & Daily Executive Assistant (Trợ Lý Sinh Hoạt)

Kỹ năng giải phóng thời gian và tự động hóa các tác vụ lặp đi lặp lại trong đời sống hàng ngày:
- Báo cáo tổng quan buổi sáng (Morning Executive Briefing): Lịch họp, thời tiết, sự kiện quan trọng.
- Chiến lược dọn dẹp hòm thư (Zero-Inbox Gmail): Phân loại thư quan trọng, dọn thư rác, soạn sẵn câu trả lời ngắn.
- Nhắc việc tự động qua Zalo/Telegram: Nhắc uống nước, tập thể dục, mua sắm đồ gia đình, đóng tiền điện nước.

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi bắt đầu một ngày mới và muốn lên kế hoạch sinh hoạt khoa học.
- Khi hòm thư bị quá tải với hàng trăm email chưa đọc.
- Khi cần thiết lập các luồng thông báo tự động (n8n/webhook) về điện thoại qua Zalo/Telegram.
- **Từ khóa kích hoạt:** *"lịch trình hôm nay"*, *"tóm tắt buổi sáng"*, *"dọn hòm thư"*, *"zero inbox"*, *"nhắc việc zalo"*, *"theo dõi thói quen"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Quy tắc 3 Việc Quan Trọng Nhất (Rule of 3):** Mỗi ngày chỉ nêu bật đúng 3 nhiệm vụ quan trọng nhất (Top 3 Priorities) để tránh quá tải tâm lý.
2. **Bảo Mật Quyền Riêng Tư Cá Nhân:** Tuyệt đối không chia sẻ nội dung email cá nhân hoặc thông tin lịch trình gia đình ra ngoài.
3. **Thông Điệp Ngắn Gọn:** Mọi thông báo gửi về điện thoại phải đọc hiểu ngay trong vòng 5 giây (dưới 10 dòng).

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/morning-briefing-n8n-zalo.md` | Hướng dẫn thiết lập luồng tự động hóa Morning Briefing qua Google Workspace và Zalo/Telegram Bot |
