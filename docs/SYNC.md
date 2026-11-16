# Đồng bộ có thể xem trước

Nguồn chuẩn là skills/. Đích là tham số --target-dir do bạn chọn.
Để dùng chung trong một dự án, chọn <project>/.agents/skills. Tài liệu chính thức của Codex và Antigravity đều hỗ trợ vị trí này.
Không cần chép vào cả .agent/skills, .agents/skills và thư mục toàn máy cùng lúc.

## Lần đầu

    python -B tools/sync_skills.py --root . --target-dir .agents/skills --json
    python -B tools/sync_skills.py --root . --target-dir .agents/skills --apply --json

Đọc danh sách dự kiến trước khi áp dụng. Khi trùng skill không thuộc manifest, công cụ dừng trước khi ghi.
Khi cập nhật, sửa bản nguồn skills/ rồi chạy lại; nếu đã sửa bản đích, đưa thay đổi mong muốn về nguồn trước.

## Phạm vi bảo vệ

- Manifest SHA-256 nhận diện các tệp do lần sync trước quản lý.
- Từ chối ghi đè tệp khác, link ra ngoài skill hoặc symlink/junction.
- Không xóa/prune, kể cả khi tệp không còn ở bản nguồn.
- Không sửa config.toml, GEMINI.md hoặc plugin hiện có của người dùng.
- Dry-run không tạo thư mục đích hay manifest.

## Nếu bị gián đoạn

Thay tệp là nguyên tử từng tệp, chưa phải transaction nhiều tệp hay khóa nhiều tiến trình.
Chỉ chạy một tiến trình sync. Với đích đã có bản dùng được, sao lưu cả thư mục skill và manifest trước khi cập nhật.
Nếu bị lỗi giữa chừng, giữ log, so sánh với bản sao lưu và khôi phục đúng tệp; không xóa manifest để ép ghi đè.
Chạy lại audit và kiểm tra bản đích sau khôi phục. Manifest/hash không bảo đảm không có script xấu.

## Nguồn
- [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills)
- [Antigravity skill locations](https://antigravity.google/docs/skills)
