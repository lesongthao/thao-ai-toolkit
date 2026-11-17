# Trích Xuất Bảng Biểu Đa Trang & Công Thức Toán Từ PDF (MinerU & MarkItDown)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Chuyển đổi các tài liệu giáo trình VinUni, bài báo khoa học ArXiv hoặc bảng thông số kỹ thuật *(Datasheet)* linh kiện bán dẫn thành văn bản Markdown sạch sẽ, không bị vỡ bảng hay mất công thức toán học.

---

## 1. Bản Chất Khó Khăn Khi Đọc Tệp PDF (Theo Feynman)

- **Tại sao copy-paste từ PDF hay bị lỗi?** Tệp PDF không lưu trữ văn bản theo đoạn văn hay hàng cột của bảng. Nó chỉ lưu các tọa độ đồ họa: *"Ký tự 'A' vẽ ở tọa độ $(x=100, y=200)$"*. Khi copy thông thường, các dòng chữ từ cột bên trái và cột bên phải sẽ bị trộn lẫn vào nhau thành mớ hỗn độn!
- **Giải pháp MinerU / MarkItDown:** Giống như một **chuyên viên đồ họa dùng mắt nhìn lại trang sách**:
  - Dùng mô hình thị giác phân tích bố cục *(Layout Analysis)*: Đâu là tiêu đề, đâu là bảng biểu, đâu là công thức toán.
  - Tái cấu trúc lại thành bảng Markdown `| Cột 1 | Cột 2 |` hoàn hảo!

---

## 2. Mã Mẫu Python: Trích Xuất Bảng Biểu Sang Định Dạng Markdown Bằng `pdfplumber`

```python
"""Module đọc bảng biểu kỹ thuật từ tệp PDF và chuyển sang Markdown sạch."""

from typing import List
import pdfplumber


def extract_tables_to_markdown(pdf_path: str) -> str:
    """Đọc toàn bộ bảng biểu trong PDF và xuất thành chuỗi Markdown.

    Args:
        pdf_path: Đường dẫn tệp PDF datasheet.

    Returns:
        str: Nội dung bảng biểu đã được định dạng Markdown.
    """
    markdown_output = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_idx, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            for t_idx, table in enumerate(tables):
                if not table or len(table) < 2:
                    continue

                markdown_output.append(f"\n### Bảng {t_idx + 1} (Trang {page_idx + 1})\n")

                # Hàng tiêu đề (Header)
                header = [str(cell).strip() if cell else "" for cell in table[0]]
                markdown_output.append("| " + " | ".join(header) + " |")
                markdown_output.append("| " + " | ".join(["---"] * len(header)) + " |")

                # Các hàng dữ liệu (Rows)
                for row in table[1:]:
                    clean_row = [str(cell).replace("\n", " ").strip() if cell else "" for cell in row]
                    markdown_output.append("| " + " | ".join(clean_row) + " |")

    return "\n".join(markdown_output)
```

---

## 3. Quy Tắc Xử Lý Công Thức Toán LaTeX
- Mọi công thức toán trích xuất từ PDF (như đạo hàm Loss function, công thức Kalman, tích chập Conv2D) đều phải được bọc trong cặp dấu `$$...$$` để trình duyệt và VS Code hiển thị công thức toán học đẹp mắt bằng KaTeX.
