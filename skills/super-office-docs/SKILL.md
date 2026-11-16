---
name: super-office-docs
description: Xử lý tài liệu văn phòng, trích xuất cấu trúc PDF phức tạp, bảng biểu đa trang, chuyển đổi Word/Excel/HTML sang Markdown sạch bằng MarkItDown và MinerU.
---

# Super Skill: Office Docs & Advanced PDF Ingestion

Bộ kỹ năng đọc hiểu, bóc tách và chuyển đổi tài liệu văn phòng (PDF, Word, Excel, PowerPoint) cấp sản xuất. Tối ưu cho pipeline dữ liệu RAG (xử lý báo cáo thường niên hàng trăm trang, tài liệu quy chế, datasheet linh kiện).

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi người dùng cần đọc file PDF nhiều trang, tài liệu scan, bảng biểu phức tạp.
- Khi cần chuẩn bị dữ liệu đầu vào (Data Ingestion) cho hệ thống RAG hoặc Vector DB.
- Khi cần xuất báo cáo Markdown sang Word/Excel hoặc chuyển đổi tài liệu.
- **Từ khóa kích hoạt:** *"đọc pdf"*, *"bóc tách tài liệu"*, *"trích xuất bảng biểu"*, *"chuyển word sang markdown"*, *"ingest tài liệu"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Bảo toàn bảng biểu (Table Structure):** Tuyệt đối không làm gãy hàng/cột khi trích xuất bảng từ PDF. Phải dùng Markdown Table hoặc JSON format.
2. **Metadata Tagging:** Mọi đoạn trích xuất phải gắn kèm số trang vật lý `page`, tiêu đề mục `section` và nguồn `source`.
3. **Loại bỏ nhiễu:** Tự động lọc bỏ trang bìa, mục lục, trang trống và số trang chân trang lặp lại.

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/markitdown-pdf-pipeline.md` | Hướng dẫn trích xuất tài liệu đa định dạng bằng MarkItDown và MinerU cho RAG Pipeline |
| `references/pdf-table-and-formula-extraction.md` | Trích xuất bảng biểu đa trang và công thức toán học từ PDF datasheet sang Markdown |
| `references/automated-excel-report-openpyxl.md` | Tự động hóa xuất báo cáo thống kê bãi xe và kiểm định ra Excel chuẩn Clean Bright |
