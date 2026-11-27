# Kiến Trúc LangGraph HITL, SSE Bền Vững & Kinh Tế Học Vận Hành AI

> Nguồn tham chiếu: [Anthropic — Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) · [Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)

## 1. Bộ Ba Kiểm Soát Chi Phí & Độ Tin Cậy (*Production Guardrail Triad*)

Trong hệ thống Agent kết nối sự kiện thời gian thực (như xử lý cảnh báo camera hay trợ lý đặt lịch), không được gọi LLM mù quáng cho 100% yêu cầu:

1. **Định tuyến 0-Token (*0-Token Low-Risk Bypass*):** Tầng tất định (`check_zone_sop_and_maintenance`) đánh giá luật cứng trước. Nếu sự kiện rủi ro thấp và nằm trong lịch bảo trì hợp lệ (không xung đột SOP), hoàn tất ngay với `0 token` và ghi nhãn `execution_mode = "bypass_low_risk"`.
2. **Suy giảm êm theo SOP (*Deterministic SOP Fallback*):** Khi nhà cung cấp LLM trả `TimeoutError`, HTTP `429` hoặc `5xx`, không bao giờ để endpoint trả lỗi `500`. Chuyển ngay sang bộ suy luận SOP cục bộ (`build_sop_fallback_analysis`) và vẫn giữ nguyên chốt chặn HITL cho mọi ca `high`/`critical`.
3. **Bền vững trạng thái `interrupt()` & Hạn mức chờ (`sweep-expired`):**
   - Lưu trạng thái đồ thị bằng `SQLiteCheckpointer` chế độ `WAL` (`busy_timeout >= 3000ms`) trên ổ đĩa bền vững (`/app/data/checkpoints.db`) để lệnh `/resume` sống sót qua container restart.
   - Ca chờ duyệt quá `HITL_TIMEOUT_MINUTES` chuyển sang `expired` và leo thang lên cấp quản lý; **tuyệt đối không bao giờ tự động phê duyệt khi quá giờ**.

```mermaid
flowchart LR
    In["Sự kiện mới"] --> Rule["Kiểm tra SOP tất định"]
    Rule -->|"Rủi ro thấp & hợp lệ"| Bypass["0-Token Bypass -> completed"]
    Rule -->|"Rủi ro trung bình+ / xung đột"| LLM{"Gọi LLM (< timeout)"}
    LLM -->|"Lỗi 429/5xx/Timeout"| SOP["SOP Fallback"]
    LLM -->|"OK"| Gate{"Cần HITL?"}
    SOP --> Gate
    Gate -->|"Không"| Done["completed"]
    Gate -->|"Có"| Wait["interrupt() -> awaiting_approval"]
    Wait -->|"Quá hạn"| Exp["sweep-expired -> expired"]
```

## 2. Phát Luồng Thời Gian Thực SSE (*Server-Sent Events*) An Toàn
- Trình duyệt `EventSource` không gửi được header `Authorization: Bearer`: cấp JWT ngắn hạn `60s` giới hạn `scope = "sse_stream"` qua `POST /auth/stream-token`.
- Cài bộ lọc access log của `uvicorn` che sạch `?token=[REDACTED]` tránh lộ JWT ngắn hạn ra stdout/file log.

## 3. Kinh Tế Học Đơn Vị (*Unit Economics & Cost-per-Task*)
- Mọi phiên đánh giá phải ghi sổ chi tiết `llm_usage_logs` (`prompt_tokens`, `completion_tokens`, `cost_usd`, `latency_ms`, `execution_mode`).
- Chỉ số vàng khi trình bày hiệu quả hệ thống là **`cost_per_successful_task`** = `(Tổng chi phí LLM toàn bộ lượt kể cả lượt lỗi/retry) / (Số ca hoàn thành đúng)`, tách riêng 3 kịch bản (lạc quan, cơ sở, bi quan khi tỷ lệ lỗi/trượt tăng).
