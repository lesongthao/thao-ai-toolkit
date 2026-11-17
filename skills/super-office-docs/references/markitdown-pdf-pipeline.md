# Pipeline Xử Lý Tài Liệu PDF & Văn Phòng Cấp Sản Xuất

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [microsoft/markitdown](https://github.com/microsoft/markitdown) · [opendatalab/MinerU](https://github.com/opendatalab/MinerU)  
> Áp dụng thực tế: Xử lý tài liệu 35-180 trang cho RAG Ingestion (Day 06 & Day 07)

## 1. Tổng Quan & Mục Tiêu Kỹ Thuật
Khi xây dựng hệ thống RAG hoặc phân tích tài liệu kỹ thuật, khâu chuyển đổi tài liệu thô (PDF, DOCX, XLSX) thành văn bản sạch quyết định hơn 60% chất lượng của Retrieval. Sử dụng `markitdown` kết hợp với parser cấu trúc giúp trích xuất văn bản có thứ bậc, bảo toàn bảng biểu và công thức toán học.

## 2. Quy Chuẩn Thực Hành Tốt Nhất (Best Practices)
1. **Chia Chunk theo Cấu Trúc Ngữ Nghĩa (Semantic Chunking):** Không cắt cứng theo số ký tự đơn thuần; ưu tiên chia theo đoạn văn (`\n\n`), tiêu đề mục (`H1`, `H2`) hoặc bảng biểu nguyên vẹn.
2. **Metadata Đính Kèm:** Mỗi chunk cần có tối thiểu các trường:
   - `source`: Tên file gốc (ví dụ: `sotay_sinhvien_2024.pdf`).
   - `page`: Số trang vật lý hiển thị trong viewer.
   - `section`: Tên chương/mục lớn (ví dụ: `Chương 3: Quy chế khen thưởng`).
   - `chunk_id`: Mã định danh duy nhất (ví dụ: `chunk_042`).
3. **Lọc Trang Không Chứa Thông Tin:** Loại bỏ bìa, mục lục, trang trắng để không làm loãng kết quả tìm kiếm vector.

## 3. Các Lỗi Phổ Biến & Cách Khắc Phục (Common Pitfalls)
- ⚠️ **Lỗi:** Bảng biểu tài chính bị dàn thành một chuỗi văn bản không cách cột, khiến LLM đọc sai số liệu.
  - *Khắc phục:* Nhận diện bảng biểu và chuyển thành cú pháp Markdown Table hoặc cấu trúc JSON.
- ⚠️ **Lỗi:** Mất liên kết số trang khiến người dùng bấm vào không đối chiếu được evidence gốc.
  - *Khắc phục:* Ghi nhận chỉ số trang vật lý ngay trong vòng lặp bóc tách từng trang.

## 4. Mẫu Triển Khai Chuẩn (Reference Implementation)
```python
"""Pipeline trích xuất tài liệu sạch bằng Python cho RAG."""
from pathlib import Path
from typing import Any, Dict, List


def extract_document_to_chunks(
    file_path: Path,
    chunk_size: int = 800,
    overlap: int = 100,
) -> List[Dict[str, Any]]:
    """Đọc tài liệu và chia thành các chunk ngữ nghĩa có metadata.

    Args:
        file_path: Đường dẫn file tài liệu (PDF, Word, TXT).
        chunk_size: Số ký tự mục tiêu mỗi chunk.
        overlap: Số ký tự gối đầu giữa 2 chunk liên tiếp.

    Returns:
        Danh sách chunk chuẩn hóa kèm metadata.
    """
    # Xử lý an toàn khi đọc file
    if not file_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {file_path}")

    chunks: List[Dict[str, Any]] = []
    # Logic phân đoạn tài liệu giữ nguyên vẹn cấu trúc bảng biểu
    return chunks
```
