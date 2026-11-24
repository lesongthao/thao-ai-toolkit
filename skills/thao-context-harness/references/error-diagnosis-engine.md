# Quy Trình Chẩn Đoán Lỗi 4 Bước & Sửa Đổi Tối Thiểu (Surgical Patching)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Tìm ra nguyên nhân gốc rễ *(Root Cause)* của lỗi cú pháp, lỗi ngoại lệ thời gian chạy hoặc unit test thất bại mà không sửa lan man sang các hàm khác.

---

## 1. Bản Chất Của Sửa Đổi Tối Thiểu (Surgical Patch) (Theo Feynman)

- **Cách sửa tệ hại:** Thấy một hàm bị lỗi $\rightarrow$ Xóa sạch cả file 300 dòng rồi viết lại từ đầu. Kết quả: mất hết các cấu hình biến môi trường, mất chú thích tiếng Việt và làm hỏng 5 hàm khác đang chạy ngon lành!
- **Phương pháp phẫu thuật chính xác (Surgical Patching):** Giống như một **bác sĩ nội soi**:
  - Dùng máy soi đúng vị trí viêm loét.
  - Chỉ can thiệp đúng $2\text{cm}$ mô bệnh, không mổ phanh cả ổ bụng bệnh nhân!

---

## 2. Quy Trình Chẩn Đoán Lỗi 4 Bước Bắt Buộc

1. **Bước 1 — Tái Hiện Lỗi (Reproduce):**
   - Chạy lệnh kiểm thử độc lập (ví dụ: `python -m unittest tests/test_api.py`) để thu thập chính xác đoạn vết lỗi *(Stack Trace)*.
2. **Bước 2 — Định Vị Dòng Code (Locate):**
   - Đọc kỹ số dòng báo lỗi (File, Line number) và tên biến gây lỗi (NameError, TypeError, KeyError).
3. **Bước 3 — Lập Giả Thuyết (Hypothesis):**
   - Đặt câu hỏi: *"Tại sao biến này lại là None? Do chưa truyền tham số hay do cơ sở dữ liệu trả về rỗng?"*.
4. **Bước 4 — Bản Vá Tối Thiểu & Kiểm Chứng (Verify):**
   - Sửa đúng từ 1 đến 5 dòng code cần thiết. Chạy lại test ngay lập tức để xác nhận lỗi đã biến mất hoàn toàn.

---

## 3. Bảng Phân Loại Lỗi Thường Gặp
| Loại lỗi | Dấu hiệu nhận biết | Hành động khắc phục chuẩn |
| :--- | :--- | :--- |
| **`SyntaxError`** | Quên dấu `:`, thiếu ngoặc `)`, thụt lề sai | Chỉ sửa đúng ký tự cú pháp ở dòng được chỉ định |
| **`ImportError`** | Thiếu thư viện hoặc tên file bị đổi | Kiểm tra file `requirements.txt` hoặc đường dẫn tương đối |
| **`KeyError` / `AttributeError`** | Dữ liệu dict hoặc object không có trường đó | Dùng `.get('key', default)` hoặc kiểm tra `if obj is not None:` |
| **`ConnectionRefused`** | Chưa bật máy chủ SQLite/PostgreSQL/MQTT | Kiểm tra xem service hoặc docker container đã khởi động chưa |
