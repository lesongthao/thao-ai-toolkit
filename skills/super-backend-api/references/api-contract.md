# Hợp Đồng API Thực Chiến: FastAPI, SSE Streaming, Rate Limiting & SQLite Migration

> Nguồn tham chiếu: [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/) · [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) · [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## 1. Hợp Đồng Điểm Cuối & Bảo Vệ Tải
1. **Chuẩn hóa trường sự kiện & Phản hồi lỗi:** Mọi sự kiện/cảnh báo có `event_id`, `source_id`, `event_type`, `severity`, `evidence_ref` và dấu thời gian chuẩn hóa múi giờ UTC ISO-8601.
2. **Sliding-Window Rate Limiter (`429` + `Retry-After`):** Gắn giới hạn tần suất cho `/auth/login`, `/chat`, `/events/{id}/analyze`; trả HTTP `429` kèm header `Retry-After` và khai báo `Retry-After` trong CORS `expose_headers` để Frontend đọc được số giây chờ.
3. **SSE Realtime & Token Ngắn Hạn:** Cấp `POST /auth/stream-token` có hiệu lực `60s` chỉ dùng cho `EventSource`; ẩn token trong access log (`?token=[REDACTED]`).

## 2. Quy Luật Nâng Cấp Lược Đồ SQLite Bền Vững (`v1 -> vN` Không Mất Dữ Liệu)
- Với ứng dụng desktop/biên nâng cấp liên tục (như chuỗi Migration `v1..v11` ở `fo4-jackpot-hunter` hay nâng cấp bảng ở `memory.db`), **không bao giờ xóa DB cũ hoặc yêu cầu cài lại từ đầu**:
  - Kiểm tra danh sách cột hiện có bằng `PRAGMA table_info(table_name)` và chạy `ALTER TABLE ... ADD COLUMN ... DEFAULT ...` một cách lũy đẳng (*Idempotent Migration*).
  - Khi bỏ một tính năng UI ở tầng Frontend, cân nhắc giữ nguyên lớp Migration DB tương thích để người dùng mở lại file `.db` cũ vẫn chạy êm không vỡ cấu trúc.
- **Thu thập đồng bộ gia tăng (*Incremental Sync Cursor*):** Xử lý đúng các bản ghi đến cùng một millisecond bằng khóa kép `(updated_at, id)` hoặc ngưỡng lọc biên khoảng kín `[started_at, reset_at]`.
