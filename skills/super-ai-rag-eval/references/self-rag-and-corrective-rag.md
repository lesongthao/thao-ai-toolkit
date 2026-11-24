# Kiến Trúc Tự Phục Hồi & Tự Sửa Sai (Self-RAG & Corrective RAG - CRAG)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Trao cho AI Agent khả năng tự kiểm tra lại tài liệu mình vừa tìm được: Nếu tài liệu sai lệch hoặc không đủ, tự động tìm kiếm nguồn khác hoặc từ chối trả lời (Abstention) thay vì sinh ra thông tin giả.

---

## 1. Chu Trình 3 Chốt Chặn Kiểm Tra Của Corrective RAG (CRAG)

```text
[Câu hỏi người dùng] ---> [Tìm kiếm trong Vector DB Chroma]
                                    │
                                    ▼
                     [Bộ Chấm Điểm Tài Liệu: Evaluator]
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        ▼                           ▼                           ▼
[Tài liệu Chuẩn Xác]        [Tài liệu Mập Mờ]         [Tài liệu Sai Hoàn Toàn]
        │                           │                           │
        ▼                           ▼                           ▼
(Sinh câu trả lời)          (Tìm kiếm Web bổ sung)     (Từ chối trả lời Abstention)
```

---

## 2. Mã Mẫu: Cơ Chế Tự Đánh Giá Độ Tự Tin Trước Khi Trả Lời

```python
"""Module đánh giá độ tự tin của tài liệu và kích hoạt cơ chế từ chối trả lời an toàn."""

from typing import Dict, List, Tuple


class CorrectiveRagGate:
    """Chốt chặn kiểm soát chất lượng dữ liệu trước khi sinh câu trả lời."""

    def evaluate_retrieval_confidence(
        self,
        retrieved_docs: List[Dict[str, Any]],
        distance_threshold: float = 0.45,
    ) -> Tuple[str, str]:
        """Quyết định hành động tiếp theo dựa trên khoảng cách vector Cosine.

        Args:
            retrieved_docs: Danh sách tài liệu trả về từ ChromaDB kèm khoảng cách distance.
            distance_threshold: Ngưỡng khoảng cách tối đa chấp nhận được (Càng nhỏ càng gần).

        Returns:
            Tuple[str, str]: (Hành động: 'GENERATE', 'WEB_SEARCH', 'ABSTAIN', Lý do).
        """
        if not retrieved_docs:
            return "ABSTAIN", "Không tìm thấy bất kỳ tài liệu nào liên quan trong kho dữ liệu."

        best_distance = retrieved_docs[0].get("distance", 1.0)

        # Khoảng cách nhỏ hơn 0.35: Dữ liệu cực kỳ khớp
        if best_distance < 0.35:
            return "GENERATE", "Tài liệu trích xuất có độ tương đồng cao, sẵn sàng sinh câu trả lời."

        # Khoảng cách từ 0.35 đến 0.50: Nghi ngờ thiếu dữ liệu
        if best_distance <= distance_threshold:
            return "WEB_SEARCH", "Tài liệu nội bộ chưa hoàn toàn bao quát, cần tìm kiếm mở rộng."

        # Khoảng cách lớn hơn 0.50: Tài liệu lạc đề hoàn toàn
        return "ABSTAIN", "Tài liệu tìm được không khớp với câu hỏi. Kích hoạt cơ chế từ chối trả lời an toàn."
```

---

## 3. Quy Tắc "Thà Nói Không Biết Còn Hơn Nói Dối" (VinUni Day 07 Rule)
Trong các hệ thống kỹ thuật y tế, xe tự hành VinFast hoặc tài chính, một câu trả lời bịa đặt *(Hallucination)* có thể gây tai nạn nghiêm trọng. Vì vậy, câu trả lời:
> *"Tôi đã tra cứu trong tài liệu nội bộ nhưng không có thông số của linh kiện này. Bạn vui lòng cung cấp thêm datasheet!"*  
luôn được chấm điểm cao hơn một câu trả lời bốc phét sai lệch!
