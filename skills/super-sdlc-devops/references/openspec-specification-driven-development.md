# Cẩm Nang Phát Triển Phần Mềm Hướng Đặc Tả OpenSpec

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Quy trình hướng đặc tả (Spec-Driven SDLC):** Triết lý kỹ thuật yêu cầu viết đặc tả kỹ thuật chi tiết và ma trận kiểm thử trước khi gõ bất kỳ một dòng mã nguồn nào.
- **Ẩn dụ đời sống:** Giống như xây dựng một cây cầu lớn: kỹ sư xây dựng bắt buộc phải vẽ bản thiết kế chi tiết, tính toán tải trọng chịu lực và được hội đồng thẩm định phê duyệt trước khi công nhân đổ mẻ bê tông đầu tiên.
- **Nguyên tắc "Không có đặc tả = Không có mã nguồn":** Mã nguồn chỉ là hiện thực hóa của bản đặc tả. Khi có lỗi phát sinh, ta kiểm tra xem bản đặc tả thiếu sót hay mã nguồn làm sai đặc tả.

## 2. Ba Trụ Cột Của Một Đề Xuất Kỹ Thuật (OpenSpec Proposal)
1. **Bối cảnh & Vấn đề (Context & Motivation):** Tại sao cần làm tính năng này? Nó giải quyết nỗi đau gì của người dùng hoặc hệ thống?
2. **Quy chuẩn kiến trúc & Giao diện (System Design & API Contracts):** Định nghĩa rõ cấu trúc dữ liệu JSON Schema, mã trạng thái HTTP, và các trường hợp biên (Edge Cases).
3. **Tiêu chuẩn nghiệm thu có thể đo đạc (Acceptance Criteria & Test Matrix):** Các bài kiểm tra định lượng rõ ràng (ví dụ: độ trễ < 50ms, tỷ lệ lỗi < 0.01%).

## 3. Khung Mẫu Đặc Tả Tính Năng Chuẩn Mực
```markdown
# ĐẶC TẢ TÍNH NĂNG: [TÊN TÍNH NĂNG]
- **Mã định danh:** SPEC-2026-IOT-001
- **Tác giả:** Lê Sông Thao (Kỹ sư hệ thống)
- **Trạng thái:** [ĐÃ PHÊ DUYỆT / IN REVIEW]

## 1. Hành Vi Đầu Vào & Đầu Ra Mong Đợi
- **Đầu vào:** Chuỗi JSON chứa mã thẻ từ RFID và biển số xe từ camera OCR.
- **Đầu ra:** Quyết định mở barie (Boolean) và ghi log vào cơ sở dữ liệu SQLite trong vòng 100ms.

## 2. Ma Trận Kiểm Thử Tình Huống Biên
| Mã kiểm thử | Tình huống đầu vào | Hành vi hệ thống mong đợi |
| :--- | :--- | :--- |
| **TC-01** | Biển số nhận diện chuẩn 100% | Mở barie, phát loa chào mừng, lưu DB |
| **TC-02** | Camera bị mờ hoặc xe đi quá nhanh | Giữ đóng barie, nháy đèn vàng cảnh báo |
| **TC-03** | Mất kết nối mạng LAN bãi đỗ | Chuyển sang cơ chế xác thực thẻ từ nội bộ |
```

## 4. Tiêu Chuẩn Thực Hành
- Mọi thay đổi về logic phải được cập nhật vào bản đặc tả trước khi sửa code (Single Source of Truth).
- Không nghiệm thu bất kỳ tính năng nào nếu thiếu các bài unit test tự động chứng minh tính năng đó thỏa mãn ma trận kiểm thử.
