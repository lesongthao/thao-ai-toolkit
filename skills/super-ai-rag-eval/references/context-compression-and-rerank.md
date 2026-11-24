# Nén Ngữ Cảnh (Context Compression) & Tái Xếp Hạng Bằng Reranker

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Cắt gọt 70% các câu văn rườm rà trong tài liệu truy xuất ra, chỉ giữ lại các câu trực tiếp trả lời câu hỏi, giúp tiết kiệm token đầu vào LLM và chống hiện tượng AI bị "lạc lối ở giữa" *(Lost in the Middle)*.

---

## 1. Bản Chất Hiện Tượng "Lạc Lối Ở Giữa" (Theo Feynman)

- **Vấn đề thực tế:** Khi nạp 10 trang tài liệu vào prompt, mô hình AI chỉ nhớ rất rõ những gì ở **đầu trang** và **cuối trang**. Những thông tin quan trọng nằm kẹp ở **giữa trang** thường bị AI bỏ quên hoàn toàn!
- **Giải pháp Feynman:** Giống như một **học sinh dùng bút dạ quang highlight**:
  - Không nhét cả cuốn sách dày vào đầu trước khi thi.
  - Dùng bút màu gạch chân đúng 3 câu cốt lõi trả lời bài thi $\rightarrow$ Vừa đọc nhanh, vừa không tốn bộ nhớ não, vừa không bao giờ nhầm lẫn!

---

## 2. Mã Mẫu: Lọc Nén Câu Văn Liên Quan Nhất (Sentence-Level Compressor)

```python
"""Module nén ngữ cảnh tài liệu trước khi đưa vào Prompt của mô hình ngôn ngữ lớn."""

import re
from typing import List


class SentenceContextCompressor:
    """Trích xuất các câu có mức độ liên quan cao nhất với câu hỏi."""

    def compress_document(
        self,
        document_text: str,
        query: str,
        max_sentences: int = 3,
    ) -> str:
        """Cắt gọt văn bản chỉ giữ lại các câu chứa từ khóa trọng tâm.

        Args:
            document_text: Đoạn văn bản dài trích xuất từ ChromaDB.
            query: Câu hỏi của người dùng.
            max_sentences: Số lượng câu tối đa giữ lại.

        Returns:
            str: Đoạn văn bản nén cô đọng nhất.
        """
        sentences = re.split(r"(?<=[.?!])\s+", document_text.strip())
        query_words = set(re.findall(r"\w+", query.lower()))

        scored_sentences = []
        for s in sentences:
            s_words = set(re.findall(r"\w+", s.lower()))
            overlap_score = len(query_words.intersection(s_words))
            scored_sentences.append((overlap_score, s))

        # Sắp xếp câu theo điểm số trùng khớp giảm dần
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [item[1] for item in scored_sentences[:max_sentences] if item[0] > 0]

        return " ".join(top_sentences) if top_sentences else document_text[:300]
```

---

## 3. Tái Xếp Hạng Bằng Mô Hình Cross-Encoder (Reranker)
- **Tầng 1 (Bi-Encoder / Dense Vector):** Nhanh, chọn ra top 20 tài liệu ứng viên.
- **Tầng 2 (Cross-Encoder / Reranker như BGE-Reranker-Large hoặc FlashRank):** Cho câu hỏi và từng tài liệu vào cùng 1 mạng nơ-ron để chấm điểm tương quan từ 0 đến 1, chọn ra duy nhất Top 3 tài liệu chính xác nhất gửi cho LLM.
