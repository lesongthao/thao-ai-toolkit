# Kỷ Luật Trực Diện & Loại Bỏ Văn Phong Lan Man (Output Discipline)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Buộc câu trả lời của AI luôn đi thẳng vào kết quả, cấu trúc gạch đầu dòng rõ ràng, giải thích cặn kẽ bản chất nhưng tuyệt đối không dùng từ ngữ rào đón, sáo rỗng hay lan man.

---

## 1. Bản Chất Đầu Ra Trực Diện (Theo Feynman)

- **Văn phong AI lan man:** *"Chào bạn! Hôm nay là một ngày tuyệt vời. Để trả lời câu hỏi của bạn, chúng ta cần xem xét bức tranh toàn cảnh của thời đại số..."* $\rightarrow$ Đọc rất mệt mỏi, tốn thời gian và gây mất tập trung!
- **Đầu ra trực diện chuẩn kỹ sư:**
  - Dòng 1: Khẳng định Có / Không hoặc đưa ra giải pháp ngay lập tức.
  - Dòng 2-5: Giải thích bản chất tại sao phải làm như vậy bằng ví dụ đời sống thực tế.
  - Khối code: Code hoàn chỉnh, có type hints, comment tiếng Việt, chạy được ngay.
  - Kết luận: Kiểm chứng đã đạt qua lệnh gì.

---

## 2. Bảng Lọc Từ Sáo Rỗng (Anti-Fluff Filter)
| Cụm từ bị cấm xuất hiện | Lý do | Cách viết thay thế |
| :--- | :--- | :--- |
| *"Không thể phủ nhận rằng..."* | Sáo rỗng, kéo dài câu | Đi thẳng vào nhận định kỹ thuật |
| *"Nhìn chung thì..."* | Thiếu chính xác, nước đôi | Đưa số liệu hoặc điều kiện cụ thể |
| *"Như chúng ta đã biết..."* | Giả định kiến thức, trịch thượng | Giải thích ngắn gọn nếu là thuật ngữ mới |
| *"Hy vọng câu trả lời này giúp ích cho bạn..."* | Khách sáo kiểu chatbot | Tóm tắt bước tiếp theo cần thực thi |

---

## 3. Định Dạng Chuẩn Của Một Câu Trả Lời Kỹ Thuật
1. **Kết quả:** Trả lời trực diện vào câu hỏi của anh Thao.
2. **Bản chất:** Giải thích theo Feynman (nguyên lý hoạt động đằng sau).
3. **Mã nguồn:** Module độc lập, khuyến nghị <= 400 dòng (chặn cứng > 600 dòng cho tệp logic, hàm <= 60 dòng), có type hints và comment tiếng Việt.
4. **Kiểm chứng:** Chỉ rõ lệnh đã chạy và bằng chứng nghiệm thu (Unit test / Audit Passed).
