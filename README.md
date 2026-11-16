# Thao AI Toolkit — nền tảng Codex + Antigravity

Bản 0.1.0 cho Windows, người mới và dự án web AI. Tám skill tự viết bằng tiếng Việt, có nguồn tham khảo, công cụ sync và bàn giao theo lượt.
Không phải bản sao toolkit của người đã chia sẻ README/user_guide. Không có tuyên bố production hay benchmark tối ưu token.

## Bắt đầu trong PowerShell

Mở terminal tại thư mục chứa tệp này:

    python -B tools/doctor.py
    python -B tools/audit.py --root .
    python -B -m unittest discover -s tests -v

Các lệnh này chạy offline, không cần API key hay package Python ngoài.

## Đưa 8 skill vào dự án hiện tại

Xem trước:

    python -B tools/sync_skills.py --root . --target-dir .agents/skills

Áp dụng:

    python -B tools/sync_skills.py --root . --target-dir .agents/skills --apply

Sync sao chép đầy đủ từng skill, có manifest SHA-256 và từ chối đụng bản không thuộc bộ hoặc bản đã sửa tại đích.
Không xóa skill khác, không prune, không sửa cấu hình toàn máy. Sau khi sync, mở phiên mới nếu công cụ chưa thấy skill.
Xem [hướng dẫn sync và khôi phục](docs/SYNC.md).

## Hai agent phối hợp

Codex lập kế hoạch/review, Antigravity triển khai. Chỉ một bên sửa cùng tập tin tại một thời điểm.
Prompt, context và kết quả nằm trong .runs/; các kết luận vẫn cần được kiểm tra bằng artifact/test.

Xem trước một lượt review, chưa gọi AI:

    python -B tools/agent_exchange.py --agent antigravity --mode review --task tasks/TOOLKIT-REVIEW.md --context docs/PRD.md

Thêm --execute để thực sự dùng CLI và hạn mức tài khoản:

    python -B tools/agent_exchange.py --agent antigravity --mode review --task tasks/TOOLKIT-REVIEW.md --context docs/PRD.md --execute

Tệp result.json ghi trạng thái kỹ thuật; response.md ghi câu trả lời. Agent trả lời không tự biến verified thành true.
Giữ lại run_dir vừa in ra để chuyển response.md cho bên tiếp theo bằng --context.

Xem [hướng dẫn hai terminal và trao đổi CLI](docs/CLI-GUIDE.md).

## Có gì trong bộ này?

| Skill | Công việc |
|---|---|
| thao-plan-spec | Yêu cầu, hợp đồng API, tiêu chí nghiệm thu |
| thao-debug | Tái hiện lỗi, nguyên nhân, bản sửa nhỏ |
| thao-fastapi | Backend FastAPI và kiểm tra quyền/trạng thái |
| thao-web-ui | Giao diện camera, cảnh báo, trạng thái lỗi |
| thao-qa | Xác minh API/UI, kết quả và giới hạn kiểm tra |
| thao-security | Phân quyền, dữ liệu và hành động của agent |
| thao-handoff | Bàn giao và bộ nhớ qua tệp |
| thao-source-research | Nguồn, giấy phép và lựa chọn cập nhật |

Các references ở trong từng thư mục skill để việc sao chép không mất phụ thuộc.
Codex dùng /skills hoặc $tên-skill; Antigravity dùng /tên-skill khi bề mặt hỗ trợ. Tên không có trong danh sách thực tế thì chưa được nạp.

## Nguồn và kiểm chứng

- [Danh mục nguồn](sources.json): tài liệu chính thức và revision upstream được ghi rõ.
- [Giấy phép và nội dung bên ngoài](NOTICE.md): MIT cho phần tự viết; vendor giữ giấy phép riêng.
- [Kết quả kiểm tra thực tế](docs/VALIDATION.md): ghi cả lỗi, giới hạn và test bị bỏ qua.
- [Đặc tả](docs/PRD.md), [kiến trúc](docs/ARCHITECTURE.md), [bàn giao](docs/HANDOVER.md).

OpenAI/Google/React/FastAPI/Playwright/OWASP là nguồn tham khảo, không phải đơn vị chứng nhận bộ này.
MCP và ứng dụng video/AI có thể cần credentials riêng; bộ nền tảng không tự cài hoặc bật chúng.
