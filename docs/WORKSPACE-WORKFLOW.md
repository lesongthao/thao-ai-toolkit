# Dùng hai AI trên mọi dự án trong AI_Workspace

Mở Codex trong đúng thư mục dự án và giao việc bằng tiếng Việt. Mặc định Codex
lập kế hoạch/review, Antigravity CLI triển khai. Bộ công cụ dùng chung ở
`C:\Users\Thao\AI_Workspace\2_Toolkit`, không cần chép mã điều phối vào mỗi dự án.

## Model mặc định

| Vai trò | Model | Mức suy luận |
| --- | --- | --- |
| Codex lập kế hoạch và review | GPT-6.1 Sol | high |
| Antigravity thực hiện | Gemini 3.8 Flash | high |

Đổi tại `agent-defaults.json` của toolkit. Mỗi lượt gọi truyền model
rõ ràng và lưu lựa chọn trong báo cáo; không chỉ dựa vào lựa chọn ở cửa sổ app.

## Bạn cần làm gì

1. Mở thư mục dự án bên trong AI_Workspace bằng Codex và bắt đầu phiên mới.
2. Nói yêu cầu, chẳng hạn: “Thêm chức năng đọc CSV và kiểm tra dữ liệu rỗng.”
3. Codex chuẩn bị bản giao việc, phạm vi file được sửa và lệnh kiểm thử phù hợp.
4. Bộ điều phối chuyển việc sang Antigravity, chạy kiểm thử rồi gửi Codex review.
5. Bạn nhận kết quả, file thay đổi và đường dẫn bằng chứng.

Tác vụ giải thích hoặc tư vấn có thể được Codex trả lời trực tiếp. Mỗi lần
thực hiện dùng hạn mức của hai tài khoản tương ứng.

## Quy tắc chung được nạp như thế nào

`~/.codex/AGENTS.md` có một mục chỉ áp dụng khi dự án nằm dưới AI_Workspace.
Mục đó trỏ đến `AI_Workspace/AGENTS.md` và tài liệu này. Cách này bao phủ cả
những dự án là Git repository riêng; chỉ đặt file ở thư mục cha chưa đủ bảo
đảm Codex tự đọc nó. Hướng dẫn riêng của từng dự án vẫn được tôn trọng.

Codex thường nạp hướng dẫn khi bắt đầu phiên. Sau lần thiết lập, mở phiên mới
để nhận quy tắc chung. Đây là hướng dẫn vận hành cho agent, không phải daemon
theo dõi mọi thao tác. Mở riêng ứng dụng Antigravity không tự khởi động Codex.

[Cơ chế nạp hướng dẫn của Codex](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

## Hợp đồng cho một tác vụ

Codex tạo hai file trong dự án: file Markdown giao việc và JSON điều phối.
Ví dụ hợp đồng `tasks/FIX-CSV.json`:

```json
{
  "schema_version": 1,
  "id": "FIX-CSV",
  "task": "tasks/FIX-CSV.md",
  "write_paths": ["src/csv_reader.py", "src/tests/test_csv_reader.py"],
  "checks": [["python", "-m", "pytest", "-q", "tests/test_csv_reader.py"]],
  "check_cwd": "src",
  "max_rounds": 3,
  "timeout": 600
}
```

Đường dẫn trong `write_paths` tính từ gốc dự án; thư mục được sửa kết thúc bằng
`/`. `check_cwd` là nơi chạy kiểm thử, mặc định `.`. Các file ví dụ phải được
đổi theo cấu trúc thực tế. Không dùng kiểm thử toolkit để nghiệm thu code của
một dự án khác. Với dự án chưa có kiểm thử, Codex phải chuẩn bị kiểm tra phù
hợp trước khi chạy; không tự dùng lệnh luôn trả thành công.

## Chạy thủ công nếu muốn

Mở terminal trong thư mục gốc dự án. Xem trước, chưa gọi AI:

```powershell
& "$env:USERPROFILE\AI_Workspace\2_Toolkit\run-agents.cmd" --task-json tasks/FIX-CSV.json
```

Thực hiện sau khi đã kiểm tra hợp đồng:

```powershell
& "$env:USERPROFILE\AI_Workspace\2_Toolkit\run-agents.cmd" --task-json tasks/FIX-CSV.json --execute
```

Hoặc chỉ định dự án từ nơi khác bằng `--root DUONG_DAN_DU_AN`. Khi dự án dùng
môi trường Python riêng, kích hoạt môi trường đó trước; các check `python` sẽ
dùng interpreter đang chạy bộ điều phối. CLI AI đăng nhập riêng theo tài khoản.

## Kết quả và giới hạn

Nhật ký của từng dự án nằm trong `.runs/`; thêm `.runs/` vào `.gitignore` của
dự án trước khi vận hành. Khóa cũng nằm tại dự án, nên hai dự án có thể chạy
độc lập, nhưng không chạy hai agent sửa cùng dự án đồng thời.

`DONE` cần có thay đổi đúng phạm vi, kiểm thử qua và reviewer trả JSON chấp
nhận. `BLOCKED`, `CHECKS_FAILED`, `SCOPE_VIOLATION` hoặc `NEEDS_REVIEW` không
phải hoàn thành. Không tự rollback, commit/push/deploy hoặc bỏ qua sandbox.

Antigravity dùng công cụ đọc/sửa file; bộ điều phối chạy check đã khai báo.
Nếu check thất bại, workflow toolkit dừng ở CHECKS_FAILED để điều tra. Nếu
review yêu cầu sửa thì chuyển lại Antigravity, tối đa số vòng đã cấu hình.
Khóa/dấu vân tay phát hiện thay đổi vượt phạm vi, không thay thế giới hạn OS.

Runtime cũ riêng của Lab 9 vẫn còn để truy lại bằng chứng. Mặc định toàn
workspace dùng toolkit chung và quy trình task JSON ở trên.
