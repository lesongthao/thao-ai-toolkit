# Biến Đổi Truy Vấn Nâng Cao: Kỹ Thuật HyDE & Multi-Query Expansion

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nâng cao chất lượng tìm kiếm RAG khi người dùng đặt câu hỏi quá ngắn, mơ hồ hoặc dùng từ đồng nghĩa bằng phương pháp sinh câu trả lời giả định *(HyDE - Hypothetical Document Embeddings)* và đa dạng hóa câu hỏi *(Multi-Query)*.

---

## 1. Bản Chất Kỹ Thuật HyDE (Theo Feynman)

- **Vấn đề câu hỏi ngắn:** Người dùng gõ *"ESP32 chân Wi-Fi"*. Trong cơ sở dữ liệu lại viết: *"Khối ADC2 gồm GPIO 0, 2, 4 bị driver RF vô hiệu hóa khi bật sóng vô tuyến"*. Vector của câu hỏi ngắn ngủi không khớp với vector của đoạn văn bản dài kỹ thuật!
- **Giải pháp HyDE:** Giống như nhờ một **chuyên viên đoán trước nội dung**:
  - Bước 1: Bảo LLM: *"Hãy viết một đoạn văn ngắn giả định trả lời câu hỏi này!"*. LLM sinh ra một đoạn văn mẫu.
  - Bước 2: Dùng chính đoạn văn giả định đó để đi tìm kiếm vector trong ChromaDB. Đoạn văn giả định có ngữ cảnh kỹ thuật giống hệt tài liệu thật $\rightarrow$ Tỷ lệ tìm trúng tài liệu tăng vọt từ 60% lên trên 90%!

---

## 2. Mã Mẫu: Kỹ Thuật Multi-Query Expansion Bằng Python

Sinh ra 3 cách diễn đạt khác nhau của cùng một câu hỏi để vét cạn tài liệu liên quan:

```python
"""Module mở rộng câu truy vấn người dùng thành nhiều góc nhìn tìm kiếm khác nhau."""

from typing import List


class QueryExpander:
    """Đa dạng hóa câu hỏi tìm kiếm để tăng độ bao phủ (Recall)."""

    def generate_alternative_queries(self, original_query: str) -> List[str]:
        """Tạo danh sách các biến thể câu hỏi khác nhau.

        Args:
            original_query: Câu hỏi gốc của người dùng.

        Returns:
            List[str]: Danh sách câu hỏi bổ sung (gồm cả câu gốc).
        """
        # Mẫu quy tắc mở rộng ngữ cảnh cho các bài toán nhúng và AI
        queries = [original_query]
        normalized = original_query.lower()

        if "esp32" in normalized and ("wifi" in normalized or "wi-fi" in normalized):
            queries.append("Xung đột giữa chân ADC và driver Wi-Fi trên ESP32 WROOM")
            queries.append("Danh sách các chân GPIO ADC1 an toàn khi phát sóng Wi-Fi")

        if "react" in normalized or "agent" in normalized:
            queries.append("Vòng lặp suy luận Thought Action Observation trong ReAct Agent")
            queries.append("Cách kiểm soát số vòng lặp tối đa và xử lý lỗi gọi công cụ")

        return queries
```

---

## 3. Quy Tắc Dung Hòa Kết Quả (Reciprocal Rank Fusion - RRF)
Khi tìm kiếm với 3 câu truy vấn mở rộng, ta thu được 3 danh sách kết quả. Bắt buộc dùng thuật toán **RRF *(Reciprocal Rank Fusion)***:
$$RRF(d) = \sum_{q \in Q} \frac{1}{60 + \text{rank}(d, q)}$$
để tính điểm tổng hợp cho từng tài liệu $d$, đưa tài liệu xuất hiện nhiều lần lên vị trí số 1.
