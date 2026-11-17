# Phối hợp CLI 0.2.0
## Một lượt
    python -B tools/agent_exchange.py --agent antigravity --mode review --task tasks/TOOLKIT-REVIEW.md --profile profiles/learn.json
    python -B tools/agent_exchange.py --agent codex --mode review --task tasks/TOOLKIT-REVIEW.md --execute

Thêm --context cho từng tệp. --profile chọn learn/work, không cấp quyền.
Hai CLI đều có thể implement; workflow mặc định Codex plan/review, Antigravity implement.
Đăng nhập tương tác trước; không đọc auth/token để xử lý lỗi.
Antigravity dùng --sandbox; nếu OS chưa hỗ trợ, báo giới hạn, không tự bỏ lớp bảo vệ.

## Nhiều lượt
    python -B tools/workflow.py --root . --task-json tasks/example-workflow.json
    python -B tools/workflow.py --root . --task-json tasks/example-workflow.json --execute

Preview không gọi AI/checks. Execute dùng hạn mức và chạy lệnh task, không chỉ đọc.
Task gồm id, task, write_paths, checks (argv), timeout, max_rounds và profile tùy chọn.
Đường dẫn tương đối dùng dấu /. Thư mục write_paths kết thúc bằng /.
Không cho hợp đồng tự sửa chính nó/task; không chạy khi IDE khác đang sửa cùng tệp.

## Kết quả
.runs/<task-id>-<id>/result.json: state, rounds, changed_files, verified.
Các thư mục từng lượt giữ response/result; verified của lượt CLI luôn false.
*-checks giữ argv, mã thoát, log cục bộ; *-evidence.md giữ diff và checks đã qua.
DONE chỉ xác nhận các cổng đã khai báo, không chứng minh production hoặc mọi tính năng.
CHECKS_FAILED dừng điều tra; không tự chuyển log thô có secret sang AI.
NEEDS_REVIEW là hết vòng hoặc chưa có chấp thuận JSON hợp lệ.
Không tự reset, commit, push, deploy hoặc mở quyền.

## Mặc định nhiều dự án

Xem [hướng dẫn toàn workspace](WORKSPACE-WORKFLOW.md). Model lấy từ
`agent-defaults.json`; Codex dùng GPT-6.1 Sol high, Antigravity dùng Gemini 3.8
Flash high. Antigravity implement dùng accept-edits với sandbox, thao tác qua
công cụ file; check do bộ điều phối chạy. `check_cwd` trong task JSON chọn thư
mục chạy kiểm thử bên trong dự án, mặc định `.`.
