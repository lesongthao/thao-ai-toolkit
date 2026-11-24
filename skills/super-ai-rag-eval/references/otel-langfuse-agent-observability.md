# Giám Sát Tác Tử Sản Xuất Với OpenTelemetry GenAI & Langfuse / Arize Phoenix

> Mức kiểm chứng: tài liệu tham khảo dựa trên chuẩn OpenTelemetry GenAI Semantic Conventions; kiểm tra cấu hình exporter và quy định ẩn dữ liệu nhạy cảm trên môi trường đích.

## 1. Cấu Trúc Phân Cấp Trace & Span Cho AI Agent

Khi vận hành trên lưu lượng thật, log văn bản rời rạc không đủ để chẩn đoán vì sao một yêu cầu chậm 8 giây hoặc tốn gấp 5 lần chi phí. Chuẩn **OpenTelemetry (OTel) GenAI** tổ chức mỗi yêu cầu người dùng thành một **Trace** gồm các **Span** con có quan hệ cha–con:
- **Root Span (`agent.run`):** Ghi `run_id`, `session_id`, phiên bản prompt/spec, trạng thái kết quả (`resolved`, `denied`, `escalated`), tổng token và tổng chi phí ước tính.
- **Child Span (`gen_ai.chat`):** Ghi tên model (`gen_ai.request.model`), `temperature`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, độ trễ từng lời gọi.
- **Child Span (`tool.execute` / `retrieval.query`):** Ghi tên công cụ, thời gian thực thi SQL/Vector DB, số lượng tài liệu thu hồi và mã trạng thái kiểm duyệt (không bao giờ ghi khóa bí mật, header xác thực hoặc PII chưa che mờ vào thuộc tính span!).

## 2. Mẫu Khởi Tạo Tracer Có Bộ Lọc Ẩn Bí Mật (Redaction Processor)

```python
from __future__ import annotations

from contextlib import contextmanager
import re
import time
from typing import Any, Iterator

SECRET_RE = re.compile(r"(Bearer\s+[A-Za-z0-9._-]+|sk-[A-Za-z0-9]{16,})", re.IGNORECASE)


def sanitize_attr(value: str) -> str:
    """Che mờ token xác thực trước khi gắn vào thuộc tính span quan sát."""
    return SECRET_RE.sub("[REDACTED]", value)


@contextmanager
def traced_step(spans: list[dict[str, Any]], name: str, kind: str, **attrs: Any) -> Iterator[dict[str, Any]]:
    """Bộ ghi span nhẹ tương thích cấu trúc OTel khi chạy cả trực tuyến lẫn ngoại tuyến."""
    started = time.perf_counter()
    clean_attrs = {k: sanitize_attr(v) if isinstance(v, str) else v for k, v in attrs.items()}
    record: dict[str, Any] = {"name": name, "kind": kind, "attributes": clean_attrs, "status": "ok"}
    try:
        yield record
    except Exception as exc:
        record["status"] = "error"
        record["error_type"] = type(exc).__name__
        raise
    finally:
        record["duration_ms"] = round((time.perf_counter() - started) * 1000.0, 2)
        spans.append(record)
```

## 3. Ba Nhóm Chỉ Số Vận Hành Cần Theo Dõi Hàng Ngày
1. **Hiệu năng & Chi phí:** Độ trễ phân vị `P50 / P95 / P99`, `cost_per_success` (tổng chi phí chia cho số yêu cầu thành công thực sự, không chia cho tổng lượt gọi thất bại).
2. **An toàn & Đường biên:** Tỷ lệ kích hoạt `policy_denied`, tỷ lệ chuyển cấp `escalated`, số lần chạm giới hạn vòng lặp `max_iterations`.
3. **Vòng phản hồi về Eval Set:** Mọi trace gặp lỗi trên môi trường thật sau khi ẩn PII được chuyển thành một mẫu mới trong tập đánh giá với trường `provenance.from_trace = <run_id>`.

## 4. Nguồn Tham Khảo Chính Thức
- OpenTelemetry GenAI Semantic Conventions: https://opentelemetry.io/docs/specs/semconv/gen-ai/
- Langfuse OpenTelemetry Integration: https://langfuse.com/docs/opentelemetry/get-started
