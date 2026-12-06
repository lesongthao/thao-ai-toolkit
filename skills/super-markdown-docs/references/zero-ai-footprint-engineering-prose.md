# Quy Chuẩn Chấp Bút Vô Hình (Zero AI Footprint) Cho Tài Liệu Kỹ Thuật & Báo Cáo

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Anthropic doc-coauthoring](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/doc-coauthoring) · Quy chuẩn Chấp Bút Vô Hình (Zero AI Footprint)

---

## 1. Triết Lý "Văn Phong Kỹ Sư Thực Chiến"

Một báo cáo học phần, tài liệu `README.md`, `PRD.md` hay `eval_card.md` chất lượng cao phải đọc tự nhiên, đanh gọn và dứt khoát như chính người kỹ sư trực tiếp xây dựng hệ thống viết ra. Người chấm bài, giảng viên hoặc đồng nghiệp đọc vào thấy ngay **dữ liệu thật, quyết định thật và giới hạn thật**, tuyệt đối không thấy bóng dáng văn mẫu của công cụ sinh văn bản.

---

## 2. Bảng Đối Chiếu Khử Văn Mẫu AI (Cấm Tuyệt Đối Cột Trái)

| Dấu hiệu "Mùi AI" bị cấm tuyệt đối | Cách viết chuẩn Kỹ sư Thực chiến (Chấp Bút Vô Hình) |
| :--- | :--- |
| Mở bài sáo rỗng: *"Trong kỷ nguyên bùng nổ công nghệ AI hiện nay, việc đánh giá mô hình đóng vai trò vô cùng thiết yếu..."* | Đi thẳng vào bài toán ở câu đầu tiên: *"Hệ thống hỗ trợ khách hàng `v1` gặp tỷ lệ ảo giác số tiền hoàn trả ở mức 18.4% (22/120 mẫu kiểm thử), đòi hỏi bổ sung cổng kiểm chứng định lượng trước khi phát hành."* |
| Cụm từ rào đón đẩy trách nhiệm: *"Theo tình huống giả định..."*, *"Ý kiến giả định..."*, *"Cần người dùng xác nhận lại..."*, *"Gợi ý cho bạn..."* | Viết khẳng định trực tiếp dựa trên mã nguồn và kết quả đo đã kiểm chứng. Nếu có câu hỏi cần xin ý kiến chủ dự án, hỏi riêng ngoài khung hội thoại trước khi xuất tệp nộp! |
| Rải biểu tượng cảm xúc máy móc ở mọi dòng: `🚀 Bước 1`, `✨ Tính năng`, `🔥 Ưu điểm`, `💡 Lưu ý` | Dành toàn bộ sức nặng cho tiêu đề phân cấp rõ ràng, bảng số liệu và hộp cảnh báo chuẩn GitHub (`[!IMPORTANT]`, `[!CAUTION]`). Trong báo cáo học thuật/nghiệm thu, **không dùng emoji trang trí**. |
| Lạm dụng cấu trúc câu đối xứng sáo rỗng: *"Không chỉ nâng cao tốc độ mà còn tối ưu hóa trải nghiệm toàn diện"* | Nêu con số đo đạc cụ thể: *"Chuyển sang `uv` và bộ đệm cục bộ rút thời gian cài đặt 39 gói thư viện từ 24.5 giây xuống 0.36 giây."* |
| In đậm máy móc 3 chữ đầu kèm dấu hai chấm ở 20 gạch đầu dòng liên tiếp | Đa dạng hóa trình bày: gom danh sách thuộc tính dài trên 4 mục thành **bảng đối chiếu**, viết đoạn văn ngắn 2–3 câu cho lập luận nhân quả. |

---

## 3. Cấu Trúc Câu "Bằng Chứng Đi Trước — Kết Luận Đi Sau" (*Evidence-First*)

Khi trình bày phân tích lỗi (*Failure Analysis*), đánh giá hiệu năng hoặc thiết kế phần cứng, luôn tuân thủ công thức 3 thành phần:

1. **Hiện tượng đo được + Định danh cụ thể:** Nêu rõ tên tệp, mã ca kiểm thử (`case_id`), hàm hoặc chân phần cứng xảy ra hiện tượng.
2. **Nguyên nhân cơ học gốc rễ (*Root Mechanism*):** Chỉ rõ dòng logic, ngưỡng số học hoặc xung đột tài nguyên gây ra lỗi.
3. **Biện pháp khắc phục & Kết quả kiểm chứng sau sửa:** Nêu thay đổi cụ thể và dẫn chứng lệnh kiểm thử đã vượt qua.

*Ví dụ chuẩn:*
> Tại ca kiểm thử `refund_fx_014`, bộ chấm điểm `substring_match` đánh trượt oan câu trả lời đúng `"1.250.000 ₫"` vì chuỗi chuẩn lưu dạng `"1,250,000 VND"`. Bộ chuẩn hóa tiền tệ mới trong `src/graders/currency.py` tách riêng giá trị số nguyên `1250000` và mã tiền tệ `VND` trước khi so khớp, nâng độ chính xác trên lát cắt đa tiền tệ từ `68.0%` lên `96.0%` (`24/25` ca đạt).

---

## 4. Danh Sách Kiểm Tra 30 Giây Trước Khi Đóng Gói Tệp `.md`

- [ ] Câu đầu tiên của tài liệu đã đi thẳng vào bài toán/hệ thống cụ thể chưa (không vòng vo giới thiệu thời đại)?
- [ ] Có sót bất kỳ cụm từ nhắc bài nội bộ nào (*"TODO"*, *"điền vào đây"*, *"giả định"*, *"ví dụ mẫu"*) không?
- [ ] Mọi con số phần trăm đều đi kèm mẫu số thực tế (ví dụ: viết `92.0% (46/50 ca)` thay vì chỉ viết `92%`)?
- [ ] Đã chạy `md_quality_check.py` đạt `0` cảnh báo cú pháp Mermaid và `0` cụm từ sáo rỗng?
