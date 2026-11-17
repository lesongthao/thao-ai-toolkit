# Kiến trúc 0.2.0
    Người dùng/task → hồ sơ learn/work → gói skill → công cụ → .runs/ → nghiệm thu

## Thành phần
- AGENTS.md là quy tắc chung; GEMINI.md dẫn về cùng nguồn.
- profiles/: tùy chọn, không chứa thông tin nhận dạng hoặc credentials.
- packs.json: ánh xạ gói; sync không có --pack giữ hành vi cũ.
- reference-index.json: đường dẫn, URL sẵn có, needs_source/needs_review.
- skills/: hướng dẫn theo nhiệm vụ; references chỉ đọc khi cần, không tự nạp tất cả.
- tools/: kiểm môi trường, audit, ingest, sync, CLI và workflow.
- vendor/: giữ upstream/giấy phép, không tự chạy.

## Workflow
    PLANNING → IMPLEMENTING → VERIFYING → REVIEWING → DONE
Lỗi → BLOCKED / CHECKS_FAILED / SCOPE_VIOLATION.
Reviewer cần sửa → vòng tiếp theo; hết max_rounds → NEEDS_REVIEW.
Reviewer trả JSON decision/findings; văn xuôi không được coi là chấp thuận.
Scope so dấu vân tay trước/sau; đây là phát hiện sau ghi, không phải sandbox.
Khóa chỉ chặn các workflow dùng công cụ này, không khóa IDE bên ngoài.
Runtime như .runs được loại khỏi snapshot. Tệp riêng tư chỉ so metadata, không đọc nội dung.

## Giới hạn
Context tối đa 32.000 ký tự, không cắt ngầm. Không tự chuyển log thô sang model.
Sync phục hồi exception nhưng chưa bảo đảm giao dịch nhiều tệp khi mất điện.
Khóa có thể còn sau khi tiến trình bị dừng cưỡng bức; kiểm PID trước khi gỡ.
Secret scanner chỉ nhận một số mẫu. CLI có thể bị chặn/hết hạn mức; không tự nâng quyền.

## Dùng chung toàn workspace

`agent-defaults.json` là nguồn model chung. `tools/cli_defaults.py` đọc/kiểm
tra model và chuẩn hóa executable Windows; prompt vẫn truyền qua stdin.
`run-agents.cmd` gọi CLI trung tâm với thư mục hiện tại là gốc dự án, hoặc
dùng `--root` rõ ràng. Check chạy tại `root/check_cwd`; log và khóa ở `root/.runs`.

Quy tắc toàn cục của Codex bổ sung một mục có điều kiện, dẫn đến
`AI_Workspace/AGENTS.md` rồi hướng dẫn vận hành trong toolkit. Không dựa vào
việc tự thừa kế file cha nằm ngoài Git root. Biến `AGENT_WORKFLOW_ACTIVE=1`
chặn khởi động lại bộ điều phối từ model đang làm một vai trò bên trong.

Antigravity thao tác bằng file tools, bộ điều phối chạy check. Phản hồi SUCCESS
có `denied_actions` vẫn thất bại. Bộ điều phối không sửa config tài khoản hoặc
đọc kho xác thực. Hướng dẫn không tự biến thành ràng buộc OS.
