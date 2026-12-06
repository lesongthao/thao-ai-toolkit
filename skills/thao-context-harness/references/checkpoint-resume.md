# Kỷ Luật Dừng Sửa, Cầu Dao 2 Lượt & Bàn Giao An Toàn

> Nguồn tham chiếu: [Superpowers Systematic Debugging (MIT)](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging) · [Letta MemGPT Tiered Memory](https://docs.letta.com/concepts/memgpt/)

## 1. Khi nào bắt buộc kích hoạt Cầu dao 2 lượt (*2-Strike Rule*)?
Dừng chỉnh sửa mã nguồn ngay và chuyển sang đối chiếu dữ liệu gốc hoặc báo cáo bế tắc cho người điều phối khi gặp **1 trong 4 dấu hiệu**:
1. Sửa liên tiếp 2 lần trên cùng một lỗi nhưng kết quả kiểm thử không tạo thêm bằng chứng mới.
2. Phát hiện lỗi nằm ở hạ tầng ngoài phạm vi kiểm soát (mạng bị chặn, dịch vụ GPU/Docker ngừng, khóa API hết hạn mức).
3. Sửa xong lỗi cục bộ nhưng làm vỡ giao diện/hợp đồng dùng chung (`contracts.py`, `schemas.ts`) với thành viên khác.
4. Sắp chạm giới hạn ngân sách lượt chạy dài mà bài toán chưa khép kín.

## 2. Quy trình 3 bước khép phiên sạch không làm mất công việc
1. **Kiểm tra trạng thái đang sửa:** Chạy `tk.py diff --root .` xem rõ từng tệp và hàm đã chạm, bảo đảm không sót khóa bí mật hay file nháp.
2. **Bảo toàn thay đổi người dùng:** Tuyệt đối không chạy `git reset --hard` hay `git clean -fd`; khi cần hoàn nguyên đúng 1 tệp đã sửa nhầm, chỉ dùng `git restore <file>`.
3. **Chốt bản bàn giao duy nhất:** Lưu bằng `tk.py handoff --project . --summary "..." --next "..." --verify "..."` để tự đính kèm `branch@commit`, đánh dấu `superseded` các bản bàn giao cũ và giúp phiên sau (dù là Antigravity hay Codex) tiếp quản ngay trong `1` lượt.
