---
name: thao-qa
description: "Kiểm thử hành vi thực tế, cổng kiểm tra theo phạm vi Git (--changed) chuẩn 400/600 dòng, dọn rác & phát hiện mã thừa 3 tầng (tk.py clean), trung thực số liệu (Mock vs Real) và bảo mật tiền bàn giao."
---

# Kiểm Chứng Chất Lượng, Vệ Sinh Kho & Bảo Mật Tiền Bàn Giao (`thao-qa`)

1. **Kiểm thử hành vi thật, không viết test hình thức:** Kiểm chứng đầu vào/đầu ra, trường hợp biên và lỗi thực tế bằng đúng trình thông dịch của dự án; chỉ kết luận đạt khi lệnh vừa chạy sau lần sửa cuối trả mã thoát `0`.
2. **Cổng kiểm tra thích ứng theo quy mô kho mã (*Harness Gate* — chuẩn `400/600` dòng, hàm `<= 60` dòng):**
   - **Dự án mới / kho cá nhân chuẩn:** Quét toàn kho để giữ kỷ luật sạch 100%:
     ```powershell
     python -X utf8 -B tools/tk.py check --root <duong_dan_du_an>
     ```
   - **Kho nhóm nhiều thành viên hoặc di sản lớn:** Dùng cờ `--changed` để kiểm tra nghiêm ngặt mọi tệp mới/đang sửa mà không bị nhiễu bởi tệp cũ của thành viên khác hay gói đóng gói (`.vite/`, `out/`):
     ```powershell
     python -X utf8 -B tools/tk.py check --root <duong_dan_du_an> --changed
     ```
3. **Dọn rác ngầm & Phát hiện mã/tệp mồ côi (`tk.py clean`):** Rà soát định kỳ bộ đệm ẩn (`__pycache__`, `.upgrade-backups`), bản dựng nặng (`out/`, `dist/`), môi trường `.venv` bài Lab ngủ đông và các module mồ côi / tệp vá tạm theo [quy trình dọn rác 3 tầng](references/workspace-janitor-and-deadcode-hygiene.md):
   ```powershell
   python -X utf8 -B tools/tk.py clean --root <duong_dan_du_an>
   ```
4. **Kỷ luật trung thực số liệu (*Anti-Mock Benchmark Gate*):** Phân biệt rạch ròi bài chạy giả lập (`mock` / dữ liệu tổng hợp) với bài đo mô hình/phần cứng thật; ghi rõ cỡ mẫu `N`, thiết bị chạy và số bài kiểm thử bị bỏ qua (`skipped`).
5. **Chặn bộ ba nguy hiểm (*Lethal Trifecta*) & Bảo mật phía máy chủ:** Kiểm tra phân quyền trên từng endpoint (không tin `role` từ client), không để tác tử vừa đọc dữ liệu nhạy cảm vừa nhận đầu vào không tin cậy kèm quyền gửi ra mạng ngoài; đảm bảo `.env`/`auth.json` không lọt vào Git theo [ma trận quyền](references/permissions.md).
6. **Kiểm toán trực quan giao diện/game:** Với ứng dụng có Playwright, kiểm tra ở cả `1280×720` và `1280×640`, đảm bảo `Bounding-Box Overlap = 0` và mở ảnh chụp thực tế để đối chứng.

Đọc [bảng nghiệm thu bằng chứng](references/evidence.md) và dùng trực tiếp [preflight_check.py](scripts/preflight_check.py) khi chỉ cần quét nhanh Python/TypeScript/secrets.
