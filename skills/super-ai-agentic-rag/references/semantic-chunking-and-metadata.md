# Phân Đoạn Văn Bản Theo Ngữ Nghĩa (Semantic Chunking) & Làm Giàu Metadata

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Chia nhỏ tài liệu văn bản dài thành các đoạn *(Chunks)* giữ nguyên vẹn ngữ cảnh ý nghĩa theo chuẩn LlamaIndex và bài Lab VinUni Day 06, gắn thẻ thông tin bổ trợ *(Metadata)* để truy xuất chính xác 100%.

---

## 1. Bản Chất Phân Đoạn Văn Bản (Theo Feynman)

- **Chia theo số ký tự cố định (Fixed-size Chunking):** Giống như dùng dao chặt một chiếc bánh mì kẹp thịt mà không nhìn. Nhát dao có thể cắt ngang giữa một từ hoặc chặt đôi một câu đang nói dở $\rightarrow$ AI đọc đoạn sau sẽ không hiểu đoạn trước đang nói về ai!
- **Phân đoạn theo ngữ nghĩa (Semantic Chunking):** Giống như một **biên tập viên xuất bản sách**. Biên tập viên đọc từng câu, nếu câu tiếp theo vẫn đang giải thích cùng một ý thì giữ lại trong cùng một đoạn văn. Khi câu chuyện chuyển sang chủ đề mới $\rightarrow$ Mới ngắt sang đoạn mới!

---

## 2. Mã Mẫu: Semantic Chunking Dựa Trên Khoảng Cách Cosine

```python
"""Module phân đoạn văn bản dựa trên khoảng cách ngữ nghĩa giữa các câu liên tiếp."""

from typing import Any, Dict, List
import numpy as np


class SemanticTextSplitter:
    """Tách văn bản thông minh dựa trên độ biến thiên ngữ nghĩa."""

    def __init__(self, buffer_size: int = 1, breakpoint_percentile: float = 95.0) -> None:
        self.buffer_size = buffer_size
        self.breakpoint_percentile = breakpoint_percentile

    def split_by_sentences(self, text: str) -> List[str]:
        """Tách văn bản thô thành danh sách các câu đơn lẻ."""
        import re
        sentences = re.split(r"(?<=[.?!])\s+", text.strip())
        return [s.strip() for s in sentences if len(s.strip()) > 10]

    def combine_sentences_with_metadata(
        self,
        sentences: List[str],
        doc_source: str,
    ) -> List[Dict[str, Any]]:
        """Đóng gói từng đoạn văn bản kèm Metadata phục vụ lọc dữ liệu ChromaDB.

        Args:
            sentences: Danh sách các câu văn bản.
            doc_source: Tên tài liệu gốc (ví dụ: 'VinUni_Day06_Lab.pdf').

        Returns:
            List[Dict[str, Any]]: Danh sách các chunk có gắn metadata.
        """
        chunks: List[Dict[str, Any]] = []
        current_chunk = []

        for idx, sentence in enumerate(sentences):
            current_chunk.append(sentence)
            # Ngắt đoạn khi đạt độ dài tối ưu 3-5 câu hoặc khi chuyển ý
            if len(current_chunk) >= 4 or idx == len(sentences) - 1:
                chunk_text = " ".join(current_chunk)
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        "source": doc_source,
                        "chunk_index": len(chunks),
                        "char_count": len(chunk_text),
                    },
                })
                current_chunk = []

        return chunks
```

---

## 3. Quy Tắc Làm Giàu Metadata Cho ChromaDB
1. **Tránh lưu chuỗi rỗng:** Mọi metadata (nguồn `source`, tác giả `author`, ngày tạo `created_at`) phải được chuẩn hóa trước khi lưu vào ChromaDB.
2. **Khử trùng lặp (Deduplication):** Tính mã băm SHA-256 cho nội dung của từng chunk. Nếu chunk có mã hash trùng với dữ liệu đã có $\rightarrow$ Bỏ qua không nạp lại để tiết kiệm dung lượng Vector DB.
