# Tra Cứu Thông Tin Chuyên Sâu Với Agent-Reach & NotebookLM

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) · [google/notebooklm-mcp](https://github.com/google/notebooklm-mcp)  
> Áp dụng thực tế: Nghiên cứu tài liệu học tập VinUni & kiến thức công nghệ thực chiến

## 1. Tổng Quan & Mục Tiêu Kỹ Thuật
Agent-Reach và NotebookLM cung cấp khả năng tiếp cận tri thức hai tầng:
1. **Tầng tri thức tĩnh (Static Knowledge):** Nạp toàn bộ giáo trình, slide bài giảng, sổ tay sinh viên vào NotebookLM để tra cứu với trích dẫn chính xác từng đoạn.
2. **Tầng tri thức động (Dynamic Intelligence):** Dùng Agent-Reach để quét tin tức, bài viết thảo luận chuyên sâu từ cộng đồng nhà phát triển (GitHub, Reddit, Twitter/X) mà không gặp rào cản phân trang phức tạp.

## 2. Quy Chuẩn Thực Hành Tốt Nhất (Best Practices)
1. **Câu Lệnh Truy Vấn Có Chủ Đích (Targeted Queries):** Đặt câu hỏi cụ thể kèm ngữ cảnh miền (Domain Context), ví dụ: *"Trong quy chế đào tạo VinUni, điều kiện để được xét học bổng kỳ phụ là gì?"*.
2. **Đối Chiếu Chéo (Cross-Verification):** Luôn so sánh thông tin từ tài liệu chính thức với thảo luận thực tế để đánh giá tính khả thi.
3. **Phân Định Rõ Ràng:** Tách bạch giữa sự thật được ghi nhận (Fact) và ý kiến nhận định (Opinion/Speculation).

## 3. Các Lỗi Phổ Biến & Cách Khắc Phục (Common Pitfalls)
- ⚠️ **Lỗi:** Tin tưởng tuyệt đối vào kết quả tìm kiếm đầu tiên mà không kiểm tra ngày phát hành tài liệu.
  - *Khắc phục:* Luôn kiểm tra mốc thời gian hiệu lực của tài liệu hoặc quy định.
- ⚠️ **Lỗi:** Đặt câu hỏi quá rộng dẫn đến câu trả lời mơ hồ, dài dòng.
  - *Khắc phục:* Áp dụng kỹ thuật Prompt Scoping: nêu rõ phạm vi, vai trò người hỏi và định dạng câu trả lời mong muốn.

## 4. Mẫu Cấu Trúc Tổng Hợp Báo Cáo Nghiên Cứu
```markdown
# Báo Cáo Nghiên Cứu: [Tên Chủ Đề]

- **Nguồn tài liệu:** [Tên tài liệu / URL]
- **Thời điểm hiệu lực:** [Tháng/Năm]
- **Người tổng hợp:** Lê Sông Thao (VinUni K5-L3A)

### 1. Kết Luận Chính (Key Findings)
- Điểm 1: ...
- Điểm 2: ...

### 2. Bằng Chứng & Dẫn Chứng Cụ Thể (Citations)
- Dẫn chứng 1: [Trang X, Mục Y]
- Dẫn chứng 2: [Trang A, Mục B]

### 3. Đề Xuất Áp Dụng Thực Tế
- Hành động 1: ...
- Hành động 2: ...
```
