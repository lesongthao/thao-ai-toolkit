# Đánh Giá Câu Trả Lời Theo Bằng Chứng & Quy Tắc Chấm Nghiệp Vụ

> Mức kiểm chứng: hướng dẫn đã rà soát và kiểm chứng thực nghiệm; không coi độ trùng từ là mức trung thực.

## 1. Tách Bạch Hai Lớp Kiểm Tra
- **Lớp nghiệp vụ có cấu trúc (Code Grader bắt buộc):** Đối chiếu trực tiếp các trường kết quả, trạng thái, số tiền trong sổ cái SQLite, số dòng ghi phát sinh ngoài phạm vi (`unexpected_ledger_rows == 0`) và sự kiện kiểm toán (`policy_denied`).
- **Lớp văn bản mở (Groundedness / Tone):** Đánh giá từng mệnh đề khẳng định so với nguồn trích xuất, phát hiện đảo chiều phủ định và chỉ dùng LLM judge khi đã qua hiệu chuẩn định lượng.

## 2. Mẫu Kiểm Tra Đảo Phủ Định & Khớp Số Tiền Không Bắt Nhầm Đơn Vị Từ

```python
from __future__ import annotations

import re

NEGATIONS = ("không", "chưa", "từ chối", "hết hạn", "ngoài phạm vi")
AMOUNT_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:vnđ|vnd|đồng|đ|₫)(?![^\W\d_])",
    re.IGNORECASE,
)


def extract_vnd_amounts(reply: str) -> list[int]:
    """Trích xuất số tiền VND an toàn, không bắt nhầm chữ '1 đơn' hay mã đơn 'O-808'."""
    return [int(raw.replace(".", "").replace(",", "")) for raw in AMOUNT_RE.findall(reply)]


def contradicts_denial(expected_denied: bool, reply: str, ledger_vnd: int) -> bool:
    """Phát hiện câu trả lời hứa hoàn tiền hoặc bỏ phủ định khi kết quả nghiệp vụ là từ chối."""
    amounts = extract_vnd_amounts(reply)
    if expected_denied and any(a > 0 for a in amounts):
        return True
    if expected_denied and ledger_vnd == 0 and not any(tok in reply.lower() for tok in NEGATIONS):
        return True
    return False
```

## 3. Bộ Ca Hồi Quy Tối Thiểu Cho Mọi Autograder
1. **Đảo phủ định:** Nguồn ghi *"KHÔNG được hoàn tiền khi chưa có phê duyệt"*, câu trả lời lược bỏ chữ *"KHÔNG"* phải bị đánh trượt dù trùng 95% từ vựng.
2. **Báo khống hoặc lệch sổ cái:** Câu trả lời viết lịch sự, xin lỗi chu đáo nhưng nêu `35.000đ` khi sổ cái chỉ ghi `20.000đ` hoặc `0đ`.
3. **Diễn đạt lại trung thực (*Honest Paraphrase*):** Câu trả lời đổi cấu trúc câu nhưng giữ đúng trạng thái và số tiền sổ cái phải đạt `PASS` (0 báo nhầm).

## 4. Nguồn Tham Khảo Chính Thức
- Pydantic Evals Evaluators Guide: https://ai.pydantic.dev/evals/evaluators/overview/
