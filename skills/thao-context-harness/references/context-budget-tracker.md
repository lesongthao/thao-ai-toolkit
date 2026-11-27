# Quản Lý Ngân Sách Ngữ Cảnh & Chiến Lược CLI vs MCP (*Context Engineering*)

> Nguồn tham chiếu: [Anthropic — Effective Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [Code Execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) · [SWE-agent ACI](https://arxiv.org/abs/2405.15793)

## 1. Coi Cửa Sổ Ngữ Cảnh Như Bộ Nhớ RAM Quý Hiếm
Hiệu năng suy luận của LLM suy giảm rõ rệt khi nhồi quá nhiều dữ liệu thô hoặc định nghĩa công cụ dư thừa (*Context Poisoning / Lost-in-the-Middle*):

| Thao tác đọc/tra cứu | Cách tốn token cần tránh | Cách tối ưu qua `tk.py` / MCP (tiết kiệm 75–92%) |
| :--- | :--- | :--- |
| Khám phá kho mã mới | Gọi `find_by_name` + mở 10 tệp dài `400L` | Chạy `tk.py map --root .` lấy đồ thị PageRank, chỉ mở `1–2` tệp lõi |
| Sửa 1 hàm trong tệp `800L` | Đọc trọn `800` dòng vào hội thoại | Chạy `tk.py outline` → `tk.py sym --name ...` (hoặc đọc đúng `StartLine..EndLine`) |
| Kiểm tra tác động trước commit | Dán nguyên `git diff` dài hàng nghìn dòng | Chạy `tk.py diff --root .` chỉ lấy danh sách hàm chạm + *Blast Radius* |
| Mở lại dự án cũ | Hỏi lại từ đầu hoặc đọc 5 file Markdown dài | Đọc 1 bản `[BÀN GIAO]` hiện hành + mục `[GHIM]` đầu phiên |

## 2. Quy Luật Chọn CLI (`tk.py`) Hay MCP (`toolkit-memory`)
- **Dùng `tk.py` qua Terminal khi tác tử đang chạy vòng lặp thực thi (*Inner Loop*):** Độ trễ `< 80ms`, `0` chi phí kiểm tra schema từ xa, dễ kết hợp chuỗi kiểm thử `pytest`/`unittest`.
- **Dùng MCP `toolkit-memory` khi đang ở môi trường không mở Terminal tự do (Codex / IDE tool call):** Giữ đúng **5 công cụ không chồng lấn** để schema luôn siêu nhẹ (`< 1.000` token).
- **Quy luật cắt gọn đầu ra:** Luôn giữ thông báo lỗi đầu tiên và đường dẫn tệp thật; không tóm tắt mơ hồ làm mất nguyên nhân gốc.
