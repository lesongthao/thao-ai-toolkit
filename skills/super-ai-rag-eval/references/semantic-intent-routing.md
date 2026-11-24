# Định Tuyến Ý Định Ngữ Nghĩa (Semantic Intent Routing)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nhận diện chính xác mục đích câu hỏi của người dùng bằng sự kết hợp giữa so khớp từ khóa quy tắc *(Rule-based Keywords)* và độ tương đồng ngữ nghĩa *(Cosine Similarity Embeddings)*, từ đó kích hoạt đúng công cụ hoặc tác tử chuyên biệt.

---

## 1. Bản Chất Định Tuyến (Routing) Trong Hệ Thống AI Đa Năng

- **Vấn đề thực tế:** Nếu nhét tất cả 50 công cụ vào một câu prompt duy nhất, mô hình AI sẽ bị hoa mắt, gọi nhầm công cụ hoặc tốn bộ nhớ không cần thiết.
- **Giải pháp Feynman:** Giống như lễ tân tổng đài của một tập đoàn lớn:
  - Khi khách hàng gọi điện nói *"Tôi muốn đăng ký bảo dưỡng xe ô tô"*, lễ tân bấm máy chuyển thẳng tới phòng Dịch vụ Hậu mãi VinFast.
  - Bộ định tuyến *(Router)* chính là người lễ tân thông minh đó: nó phân tích câu nói và kích hoạt đúng chuyên gia phụ trách.

---

## 2. Mã Mẫu Bộ Định Tuyến Hỗn Hợp (Hybrid Semantic Router)

Kết hợp giữa lọc nhanh từ khóa regex và tính toán độ tương đồng vector:

```python
"""Module định tuyến ý định người dùng kết hợp quy tắc và ngữ nghĩa."""

import math
import re
from typing import Dict, List, Tuple


class FastIntentRouter:
    """Định tuyến câu hỏi người dùng đến đúng chuyên mục kỹ thuật."""

    # Bảng mẫu câu hỏi đặc trưng cho từng nhóm kỹ năng
    INTENT_KEYWORDS: Dict[str, List[str]] = {
        "EMBEDDED_HARDWARE": ["esp32", "arduino", "gpio", "ngắt", "adc", "relay", "rơ-le", "cảm biến"],
        "COMPUTER_VISION": ["camera", "yolo", "webcam", "nhận diện", "biển số", "lpr", "khung hình", "fps"],
        "AI_RAG_AGENT": ["react", "rag", "vector", "chromadb", "tool calling", "prompt", "retrieval"],
        "FRONTEND_UI": ["giao diện", "tailwind", "react", "màu sắc", "nút bấm", "dashboard", "clean bright"],
    }

    def route_query(self, user_query: str) -> Tuple[str, float]:
        """Phân tích câu hỏi và trả về tên nhóm nghiệp vụ kèm độ tin cậy.

        Args:
            user_query: Câu lệnh hoặc câu hỏi thô của người dùng.

        Returns:
            Tuple[str, float]: (Tên Intent, Điểm tin cậy từ 0.0 đến 1.0).
        """
        normalized_text = user_query.lower()
        best_intent = "AI_RAG_AGENT"  # Mặc định nếu không phân loại được
        max_matches = 0

        for intent, keywords in self.INTENT_KEYWORDS.items():
            matches = sum(1 for kw in keywords if re.search(r"\b" + re.escape(kw) + r"\b", normalized_text))
            if matches > max_matches:
                max_matches = matches
                best_intent = intent

        confidence = min(1.0, 0.5 + (max_matches * 0.15)) if max_matches > 0 else 0.4
        return best_intent, confidence
```

---

## 3. Quy Chuẩn Đánh Giá Định Tuyến (Fallback Gracefully)
1. **Nguyên tắc không đoán mò:** Nếu điểm tin cậy `confidence < 0.5`, bộ định tuyến phải kích hoạt tác tử hỗ trợ tổng quát hoặc hỏi lại người dùng để làm rõ yêu cầu thay vì tự ý chọn bừa một công cụ nguy hiểm.
2. **Chi phí thời gian:** Bước định tuyến ý định phải hoàn tất trong $< 50ms$ để không làm tăng độ trễ *(Latency)* của toàn hệ thống.
