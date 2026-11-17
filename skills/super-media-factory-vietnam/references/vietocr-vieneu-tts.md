# Tích Hợp VietOCR & VieNeu-TTS Cho Đồ Án Tiếng Việt

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [pbcquoc/vietocr](https://github.com/pbcquoc/vietocr) · [pnnbao97/VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS)  
> Áp dụng thực tế: Xử lý tài liệu tiếng Việt, demo sản phẩm thực chiến

## 1. Tổng Quan & Mục Tiêu Kỹ Thuật
Tiếng Việt có hệ thống thanh điệu và bảng chữ cái đặc thù (nguyên âm có dấu mũ, móc). Các mô hình OCR và TTS quốc tế thường gặp lỗi mất dấu hoặc phát âm gượng gạo. Sự kết hợp giữa **VietOCR** (nhận diện dựa trên kiến trúc Transformer-OCR tối ưu cho tiếng Việt) và **VieNeu-TTS** (tổng hợp giọng nói 48kHz giàu biểu cảm) tạo nên bộ giải pháp hoàn chỉnh cho các bài toán bản địa.

## 2. Quy Chuẩn Thực Hành Tốt Nhất (Best Practices)
1. **Tiền Xử Lý Ảnh (Pre-processing for OCR):**
   - Chuyển ảnh về thang độ xám (Grayscale), cân bằng độ tương phản (CLAHE).
   - Xoay thẳng văn bản (Deskew) trước khi đưa vào mô hình nhận diện.
2. **Chuẩn Hóa Văn Bản Đầu Vào (Text Normalization for TTS):**
   - Đọc số thành chữ: `150.000đ` $\to$ `một trăm năm mươi nghìn đồng`.
   - Đọc ngày tháng: `16/11/2026` $\to$ `ngày mười sáu tháng mười một năm hai nghìn không trăm hai mươi sáu`.
   - Ngắt câu bằng dấu phẩy, dấu chấm để tạo nhịp thở tự nhiên.
3. **Quản Lý Băng Thông & Tài Nguyên:** Chạy mô hình lượng tử hóa hoặc batch processing khi xử lý nhiều trang tài liệu cùng lúc.

## 3. Các Lỗi Phổ Biến & Cách Khắc Phục (Common Pitfalls)
- ⚠️ **Lỗi:** Chữ có dấu bị biến thành ký tự lạ (Mojibake hoặc Unicode tổ hợp NFD).
  - *Khắc phục:* Luôn dùng `unicodedata.normalize('NFC', text)` trước khi lưu trữ hoặc xử lý tiếp.
- ⚠️ **Lỗi:** Tốc độ đọc TTS quá nhanh hoặc không ngắt nhịp ở các thuật ngữ kỹ thuật viết tắt.
  - *Khắc phục:* Thêm thẻ ngắt nhịp hoặc phiên âm tiếng Việt cho các từ viết tắt (ví dụ: `AI` $\to$ `ây-ai`, `IoT` $\to$ `ai-ô-ti`).

## 4. Mẫu Cấu Trúc Xử Lý Tiếng Việt Chuẩn
```python
"""Module chuẩn hóa văn bản tiếng Việt cho OCR và TTS."""
import unicodedata
from typing import str


def normalize_vietnamese_text(raw_text: str) -> str:
    """Chuẩn hóa văn bản tiếng Việt về dạng Unicode NFC chuẩn.

    Args:
        raw_text: Văn bản thô nhận từ OCR hoặc người dùng.

    Returns:
        Văn bản đã chuẩn hóa, loại bỏ khoảng trắng thừa.
    """
    if not raw_text:
        return ""
    # Chuẩn hóa Unicode dựng sẵn (NFC)
    normalized = unicodedata.normalize("NFC", raw_text)
    # Loại bỏ khoảng trắng thừa
    cleaned = " ".join(normalized.strip().split())
    return cleaned
```
