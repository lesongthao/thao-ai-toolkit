# Thao AI Toolkit 0.5.0
Bộ kỹ năng tiếng Việt cho học tập, công việc và phối hợp Codex–Antigravity.
30 kỹ năng chia theo 9 gói; 149 tài liệu tham khảo có mức kiểm chứng rõ kèm bộ kiểm toán Preflight, Game 3D, Markdown & UI.
Python 3.12+, công cụ nền không cần package ngoài. CLI AI cần đăng nhập và dùng hạn mức tài khoản.

## Bắt đầu
    python -X utf8 -B tools/doctor.py
    python -X utf8 -B tools/audit.py --root .
    python -X utf8 -B -m unittest discover -s tests -v
    python -B tools/packs.py

## Chọn gói cho dự án
    python -B tools/sync_skills.py --root . --target-dir ../du-an/.agents/skills --pack core
    python -B tools/sync_skills.py --root . --target-dir ../du-an/.agents/skills --pack embedded --pack ai --apply

Mặc định xem trước; chọn gói luôn kèm lõi. Bỏ --pack giữ tương thích đồng bộ toàn bộ.
Không prune skill cũ hoặc sửa plugin toàn máy. [Đồng bộ](docs/SYNC.md).

## Học/làm việc
Hồ sơ [mặc định](profiles/default.json), [học tập](profiles/learn.json), [ví dụ phần cứng](profiles/thao.example.json) là tùy chọn.
Hồ sơ riêng lưu profiles/local.json, Git bỏ qua; không chứa credentials.
[Hướng dẫn](docs/USER_GUIDE.md), [gói](packs.json).

## Phối hợp AI
    python -B tools/agent_exchange.py --agent antigravity --mode review --task tasks/TOOLKIT-REVIEW.md --profile profiles/learn.json
    python -B tools/workflow.py --root . --task-json tasks/example-workflow.json

Chưa gọi AI cho đến khi thêm --execute. Kiểm task/checks trước; không chạy cùng lúc agent khác sửa cùng tệp.
Luồng: kế hoạch → triển khai → checks → review; có khóa, giới hạn vòng và phát hiện vượt phạm vi.
[CLI](docs/CLI-GUIDE.md), [bàn giao](docs/HANDOVER.md), [kiểm chứng](docs/VALIDATION.md).
[Đặc tả](docs/PRD.md), [kiến trúc](docs/ARCHITECTURE.md), [nguồn](sources.json), [giấy phép](NOTICE.md).
Không có chứng nhận doanh nghiệp, cam kết tiết kiệm token hoặc hiệu năng phần cứng khi chưa đo.

## Dùng chung trong AI_Workspace

[Hướng dẫn](docs/WORKSPACE-WORKFLOW.md): một toolkit cho mọi dự án, model mặc
định tại `agent-defaults.json`, hợp đồng và kiểm thử riêng cho từng tác vụ.
Chạy `run-agents.cmd --task-json tasks/TASK.json` tại dự án để xem trước; thêm
`--execute` để thực hiện công việc đã được giao.
