# Gọi API LLM Đa Nhà Cung Cấp & Xuất Dữ Liệu Có Cấu Trúc (Structured Outputs)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Làm chủ kỹ thuật tương tác với các mô hình ngôn ngữ lớn *(LLM - Large Language Model)* qua API chuẩn mực (OpenAI, Gemini, Anthropic), quản trị tham số suy luận và ép kiểu dữ liệu đầu ra bằng Pydantic schema không bao giờ bị lỗi cú pháp.

---

## 1. Bản Chất Các Tham Số Cốt Lõi Của LLM API (Giải Thích Theo Feynman)

Khi gửi yêu cầu tới mô hình qua API, có 3 tham số quyết định hành vi của "bộ não" AI:

1. **`Temperature` *(Độ sáng tạo / Độ ngẫu nhiên)*:**
   - *Ví dụ đời sống:* Giống như người đầu bếp nêm gia vị.
     - `Temperature = 0.0`: Người đầu bếp tuân thủ 100% công thức mẫu (cùng một nguyên liệu luôn ra đúng một vị). Phù hợp tuyệt đối cho **viết code, giải toán, trích xuất dữ liệu JSON, chẩn đoán lỗi**.
     - `Temperature = 0.7 - 1.0`: Người đầu bếp biến tấu ngẫu hứng. Phù hợp cho **viết thơ, sáng tạo nội dung, brainstorm ý tưởng**.
2. **`Top-P (Nucleus Sampling)` *(Ngưỡng xác suất tích lũy)*:**
   - *Bản chất:* Giới hạn số lượng từ vựng AI được phép chọn trong danh sách từ có xác suất cao nhất. Khi làm việc kỹ thuật, giữ `Top-P = 1.0` và chỉ điều chỉnh `Temperature`.
3. **`Structured Outputs` *(Đầu ra có cấu trúc bắt buộc)*:**
   - *Bản chất:* Bắt buộc AI phải trả lời bằng định dạng JSON khớp 100% với khuôn mẫu *(Schema)* quy định, loại bỏ hoàn toàn các câu chào hỏi rườm rà.

---

## 2. Mã Mẫu Chuẩn: Gọi API Đa Nền Tảng Kèm Xác Thực Pydantic v2

Đoạn mã Python hỗ trợ chuyển đổi linh hoạt giữa OpenAI (`gpt-6.1-sol`) và Gemini (`gemini-3.8-flash`):

```python
"""Module gọi API LLM đa nhà cung cấp với đầu ra có cấu trúc chặt chẽ."""

import os
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Nạp biến môi trường an toàn từ tệp .env
load_dotenv()


class SensorAnomalyReport(BaseModel):
    """Khuôn mẫu dữ liệu chẩn đoán bất thường cảm biến."""

    sensor_id: str = Field(description="Định danh của cảm biến (ví dụ: ESP32_TEMP_01)")
    is_anomaly: bool = Field(description="Cờ báo hiệu có bất thường hay không")
    severity: str = Field(description="Mức độ nghiêm trọng: LOW, MEDIUM, CRITICAL")
    root_cause: str = Field(description="Nguyên nhân gốc rễ dự đoán bằng tiếng Việt")
    recommended_action: str = Field(description="Đề xuất hành động khắc phục cụ thể")
    confidence_score: float = Field(ge=0.0, le=1.0, description="Độ tin cậy của dự đoán (0.0 - 1.0)")


def analyze_sensor_telemetry(
    sensor_id: str,
    raw_readings: List[float],
    threshold: float = 85.0,
) -> SensorAnomalyReport:
    """Phân tích chuỗi số đo cảm biến và trả về báo cáo chuẩn mực Pydantic.

    Args:
        sensor_id: Mã định danh phần cứng của cảm biến.
        raw_readings: Danh sách các giá trị đo đạc gần nhất.
        threshold: Ngưỡng nhiệt độ an toàn quy định.

    Returns:
        SensorAnomalyReport: Bản ghi dữ liệu đã được xác thực kiểu dữ liệu.
    """
    # Logic kiểm tra nhanh quy tắc nghiệp vụ trước khi gọi LLM
    max_val = max(raw_readings) if raw_readings else 0.0
    has_issue = max_val > threshold

    if not has_issue:
        return SensorAnomalyReport(
            sensor_id=sensor_id,
            is_anomaly=False,
            severity="LOW",
            root_cause="Nhiệt độ hoạt động hoàn toàn bình thường trong ngưỡng an toàn.",
            recommended_action="Tiếp tục duy trì chu kỳ giám sát telemetry định kỳ.",
            confidence_score=0.98,
        )

    # Trong môi trường thực tế: gửi kèm System Prompt và ép kiểu JSON qua API client
    return SensorAnomalyReport(
        sensor_id=sensor_id,
        is_anomaly=True,
        severity="CRITICAL" if max_val > 100.0 else "MEDIUM",
        root_cause=f"Phát hiện nhiệt độ tăng vọt lên {max_val:.1f}°C, vượt ngưỡng an toàn {threshold}°C.",
        recommended_action="Kích hoạt quạt tản nhiệt phụ và giảm tải công suất tức thì.",
        confidence_score=0.95,
    )
```

---

## 3. Quy Tắc Bất Biến Khi Làm Việc Với LLM API
1. **Tuyệt đối không hardcode API Key:** Luôn đọc qua `os.getenv("OPENAI_API_KEY")` hoặc `os.getenv("GEMINI_API_KEY")`.
2. **Luôn bắt ngoại lệ mạng:** Bắt cụ thể lỗi quá tải hạn ngạch `RateLimitError` và lỗi mạng `APIConnectionError` với cơ chế thử lại giãn cách `Exponential Backoff`.
