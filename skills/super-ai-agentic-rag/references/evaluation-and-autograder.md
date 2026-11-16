# Đánh Giá Tự Động & Chấm Điểm AI Agent (Evaluation & Autograder)

> **Mục tiêu:** Xây dựng hệ thống tự động kiểm thử và chấm điểm *(Autograder)* cho Agent theo chuẩn công nghiệp (Ragas, TruLens) và giáo trình VinUni Level 3 (Day 03 Tool Eval, Day 04 ReAct Benchmark).

---

## 1. Tại Sao Phải Chấm Điểm AI Bằng Thước Đo Khoa Học? (Theo Feynman)

- **Cảm tính con người:** *"Nhìn câu trả lời này có vẻ thông minh đấy!"* $\rightarrow$ Rất nguy hiểm vì AI có thể đang "bốc phét" một cách mượt mà *(Hallucination)*.
- **Thước đo khoa học:** Giống như ban giám khảo chấm thi lái xe ô tô. Có 3 tiêu chí sống còn:
  1. **Độ Trung Thực Căn Cứ *(Faithfulness)*:** Câu trả lời có đúng 100% dựa trên tài liệu được nạp vào hay tự bịa ra?
  2. **Độ Liên Quan *(Answer Relevance)*:** Người dùng hỏi đi hướng đông, AI có trả lời về hướng đông không hay lan man sang hướng tây?
  3. **Độ Chính Xác Ngữ Cảnh *(Context Precision)*:** Tài liệu vector truy xuất ra có trúng tim đen của bài toán không?

---

## 2. Mã Mẫu Bộ Chấm Điểm Tự Động (LLM-as-a-Judge Autograder)

```python
"""Module chấm điểm tự động câu trả lời của AI Agent dựa trên căn cứ thực tế."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class EvalScoreResult(BaseModel):
    """Kết quả đo lường chất lượng câu trả lời."""

    faithfulness_score: float = Field(ge=0.0, le=1.0, description="Điểm trung thực căn cứ (0 - 1)")
    relevance_score: float = Field(ge=0.0, le=1.0, description="Điểm liên quan câu hỏi (0 - 1)")
    passed: bool = Field(description="Đạt chuẩn nghiệm thu hay không (Ngưỡng >= 0.8)")
    critique: str = Field(description="Nhận xét phản biện kỹ thuật bằng tiếng Việt")


def evaluate_agent_response(
    question: str,
    retrieved_context: str,
    agent_answer: str,
    min_threshold: float = 0.8,
) -> EvalScoreResult:
    """Đánh giá chất lượng câu trả lời của Agent dựa trên tài liệu trích xuất.

    Args:
        question: Câu hỏi ban đầu của người dùng.
        retrieved_context: Đoạn văn bản kiến thức đã tìm được từ ChromaDB.
        agent_answer: Câu trả lời do Agent sinh ra.
        min_threshold: Điểm sàn để vượt qua bài kiểm tra.

    Returns:
        EvalScoreResult: Kết quả đánh giá chi tiết.
    """
    # Kiểm tra xem các thực thể mấu chốt trong tài liệu có xuất hiện trong câu trả lời không
    context_words = set(retrieved_context.lower().split())
    answer_words = set(agent_answer.lower().split())

    overlap = len(context_words.intersection(answer_words))
    faithfulness = min(1.0, overlap / max(1, len(answer_words) * 0.4))
    relevance = 0.95 if any(q_word in agent_answer.lower() for q_word in question.lower().split() if len(q_word) > 3) else 0.5

    passed = (faithfulness >= min_threshold) and (relevance >= min_threshold)

    return EvalScoreResult(
        faithfulness_score=round(faithfulness, 2),
        relevance_score=round(relevance, 2),
        passed=passed,
        critique="Câu trả lời bám sát ngữ cảnh trích xuất và giải quyết đúng trọng tâm câu hỏi."
        if passed
        else "Cảnh báo: Câu trả lời chứa thông tin không có trong tài liệu căn cứ hoặc lạc đề.",
    )
```

---

## 3. Tiêu Chí Nghiệm Thu Điểm Chuẩn (VinUni Benchmark)
- **Vòng lặp ReAct Loop (Day 04):** Bắt buộc vượt qua 95/100 bài test tự động trước khi nộp bài.
- **Cơ chế từ chối trả lời (Abstention - Day 07):** Khi `retrieved_context` trống rỗng, Agent bắt buộc phải trả lời: *"Xin lỗi, tài liệu nội bộ hiện tại không có thông tin về vấn đề này"* thay vì cố đoán mò.
