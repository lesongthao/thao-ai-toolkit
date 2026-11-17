# Hướng Dẫn Quét Hóa Đơn & Săn Deal Tiêu Dùng Thông Minh

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [pbcquoc/vietocr](https://github.com/pbcquoc/vietocr) · [D4Vinci/Scrapling](https://github.com/D4Vinci/Scrapling) · [congminh1254/shopee-sdk](https://github.com/congminh1254/shopee-sdk)  
> Mục tiêu: Tự động hóa quản lý chi tiêu cá nhân và tiết kiệm từ 15-30% chi phí mua sắm

## 1. Pipeline Quét Hóa Đơn Tự Động Vào Excel (Invoice to Ledger)
1. **Tiền xử lý ảnh:** Chụp ảnh hóa đơn thẳng góc, đủ ánh sáng.
2. **VietOCR trích xuất thực thể (NER):**
   - Tên đơn vị bán lẻ (Cửa hàng / Nhà hàng).
   - Ngày giao dịch (`DD/MM/YYYY`).
   - Tổng số tiền thanh toán (`Total Amount VND`).
   - Danh mục chi tiêu: `Ăn uống`, `Thiết bị`, `Hóa đơn sinh hoạt`, `Y tế`.
3. **Cập nhật sổ thu chi:** Tự động ghi vào file Excel `chi_tieu_2026.xlsx` có sẵn công thức tính lũy kế tháng.

## 2. Chiến Lược Bot Săn Deal Công Nghệ & Vé Máy Bay
- **Cơ chế theo dõi giá (Price Drop Alert):**
  - Quét trang sản phẩm định kỳ (mỗi 6 tiếng một lần).
  - So sánh giá hiện tại với giá trung bình 30 ngày trước đó để nhận diện "giảm giá ảo".
  - Chỉ gửi thông báo khi mức giảm thực sự $\geq 15\%$ hoặc có mã voucher lớn.
- **Săn vé máy bay giá rẻ:** Quét các khung giờ vàng (đêm muộn hoặc sáng sớm giữa tuần) để gợi ý thời điểm mua vé tối ưu.

## 3. Checklist Rà Soát Hợp Đồng Thuê Nhà An Toàn
Trước khi ký hợp đồng thuê trọ / căn hộ, AI rà soát 4 điểm nóng:
1. **Điều khoản đặt cọc:** Quy định cụ thể trong trường hợp nào được hoàn cọc 100%, thời gian hoàn cọc tối đa bao nhiêu ngày sau khi trả nhà.
2. **Giá điện, nước, dịch vụ:** Có ghi rõ đơn giá theo số công tơ nhà nước hay giá khoán tư nhân.
3. **Thời hạn báo trước khi chuyển đi:** Thông thường là 30 ngày; nếu hợp đồng ghi 60-90 ngày thì cần đàm phán lại.
4. **Trách nhiệm bảo trì thiết bị:** Hư hỏng do hao mòn tự nhiên (điều hòa, máy giặt cũ) ai chịu chi phí.
