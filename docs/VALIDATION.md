# Kết quả kiểm tra 0.2.0 — 2026-11-17

## Đã thực hiện trên bản nâng cấp
| Kiểm tra | Kết quả |
| --- | --- |
| python -X utf8 -B -m unittest discover -s tests -q | 52 ca: 50 đạt, 2 bỏ qua do Windows không cho tạo symlink; mã thoát 0 |
| tools/audit.py --root . | Đạt: 27 skill, links/code-span reference, cú pháp/giới hạn Python, nguồn và danh mục |
| Đồng bộ vào thư mục tạm | 153 tệp (152 tệp skill/reference + manifest); lần hai actions=[] |
| tools/sync_skills.py --pack core (dry-run) | Chỉ chọn 6 skill lõi; chưa ghi đích |
| tools/workflow.py với tasks/example-workflow.json | Preview hợp đồng hợp lệ, chưa gọi model hoặc checks |

Các ca mới thực sự kiểm hành vi: traversal, ghi đè, thiếu SKILL, URL không hợp lệ,
reference code-span hỏng, gói thiếu skill, khóa sync, phục hồi lỗi ghi, hợp đồng tự sửa,
checks lỗi, model lỗi, thiếu artifact, sửa ngoài scope, review sai/hết vòng.
Các check subprocess trong test có chạy thực và đối chiếu mã thoát.
Agent trong test workflow là mô phỏng; không giả định model luôn làm đúng.

## Chưa kiểm chứng
- Đã chạy trọn một task ví dụ trên hai backend thật; chưa đánh giá task lớn.
- Chưa chạy camera/phần cứng/YOLO, chưa đo FPS hoặc độ chính xác.
- Chưa xác minh toàn bộ nội dung/nguồn của 125 references; xem reference-index.json.
- Chưa cài/chạy các mục MCP. Hai lệnh package và repo GitHub đã đối chiếu tài liệu chính thức.
- Chưa chạy CI trên GitHub/Linux. Tệp workflow CI mới được chuẩn bị.
- Ruff chưa cài trong môi trường này nên chưa chạy lint; không coi audit là thay thế lint.

## Giới hạn vận hành
Scope phát hiện sau khi ghi, không ngăn hành động ở cấp OS. Thư mục runtime bị loại khỏi snapshot.
Checks là lệnh đáng tin do người vận hành khai báo; chạy task không tin cậy có thể gây hại.
Khóa không chặn IDE bên ngoài; phải bảo đảm một người sửa cùng tệp.
Sync phục hồi lỗi bắt được, chưa chống mất điện giữa nhiều tệp.
Secret scanner chỉ nhận một số mẫu; log cục bộ không tự an toàn vì được Git bỏ qua.
Timeout/max_rounds không phải trần chi phí cứng.

## Kiểm tra sau áp dụng
Lần áp dụng đầu audit quét cả .upgrade-backups và báo lỗi từ tài liệu cũ; unit tests vẫn đạt.
Đã sửa loại trừ backup ở gốc, thêm hồi quy xác nhận thư mục cùng tên nằm trong skill vẫn được kiểm tra.
Bản sửa đã chạy 52 ca: 50 đạt, 2 bỏ qua; audit đạt trước khi áp dụng bổ sung.

## Workflow thật — 2026-11-17
- Run: .runs/EXAMPLE-WORKFLOW-9fc7031c.
- Codex plan → Antigravity implement → unittest ví dụ → Codex review.
- Kết quả: DONE, verified=true, 1 vòng; chỉ sửa examples/generated/hello.py.
- Check exit 0; reviewer trả decision=approved, findings=[].
- Đồng bộ .agents của toolkit: 145 tệp cập nhật, preview sau đó actions=[].
- Antigravity báo input_tokens=37535, output_tokens=2098, total_tokens=39633;
  đây là usage một lượt do CLI trả về, chưa phải tổng tiền hay tổng hai CLI.
- Kết quả chứng minh một nhiệm vụ nhỏ trên máy này, không bảo đảm mọi task/model.
- Audit tại toolkit gốc sau task: đạt 27 skill.
# Kiểm chứng mở rộng toàn AI_Workspace — 18/11/2026

Thực hiện trên bản staging trước khi cập nhật toolkit dùng chung:

- Unittest: 67 bài, 65 đạt và 2 bài symlink bị bỏ qua do quyền Windows.
- Audit: ok=true, errors=[]; sync dry-run: ok=true, files_changed=0.
- Thử hai AI thật trên dự án mẫu riêng: Codex GPT-6.1 Sol high lập kế hoạch,
  Antigravity Gemini 3.8 Flash high tạo duy nhất demo.py, kiểm thử thật qua và
  Codex review chấp nhận. Kết quả DONE, verified=true sau 1 vòng.
- Hồi quy mô phỏng kiểm tra pinned models cho hai project root, check_cwd,
  chặn workflow lồng, từ chối quyền và chuẩn hóa lệnh Windows.

Bằng chứng live lưu cục bộ trong dự án Lab 9:
`.workspace-rollout/demo-project/.runs/WORKSPACE-LIVE-DEMO-*/result.json`.
Đây là ví dụ nhỏ chứng minh đường thực thi; chưa chứng minh chất lượng trên
mọi dự án hoặc mọi loại tác vụ. Các bài kiểm thử của từng dự án vẫn cần được
chọn riêng.

