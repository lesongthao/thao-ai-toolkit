---
name: thao-qa
description: "Kiểm thử hành vi, rà soát bảo mật quyền/bí mật và chạy cổng kiểm tra tiền bàn giao tổng hợp (giới hạn 300/500 dòng, Type Hints, rò rỉ .env/token, CRLF/LF, UI Slop, Markdown/Mermaid) trước khi chốt bàn giao hoặc mở PR."
---

# Kiểm Chứng Chất Lượng & Bảo Mật Tiền Bàn Giao (`thao-qa`)

1. Chọn kiểm tra theo tác động thay đổi thực tế; không viết test giả chỉ lặp lại cấu trúc triển khai.
2. Luôn chạy bằng đúng interpreter của dự án; chỉ báo đạt khi vừa chạy sau lần sửa cuối với mã thoát `0`, ghi rõ lệnh, số ca và phạm vi (kể cả phần skipped).
3. **Rà soát bảo mật bắt buộc:** Kiểm tra xác thực/phân quyền trên từng endpoint, không tin role do client gửi, không lộ `.env`/token/`auth.json` trong mã nguồn hay Git; đọc [ma trận quyền](references/permissions.md) khi có từ 2 vai trò trở lên.
4. **Chạy cổng kiểm tra tổng hợp 1 lệnh trước khi bàn giao** (hoặc `scripts/preflight_check.py`):

```powershell
python -X utf8 -B tools/check.py --root <duong_dan_du_an>
```

5. Với giao diện Web/Game có Playwright, kiểm tra ở cả `1280×720` và `1280×640`, bảo đảm không tràn ngang, không chồng lấn khung chữ (`Bounding-Box Overlap = 0`) và xem lại ảnh chụp thật.

Đọc [bảng nghiệm thu bằng chứng](references/evidence.md) và dùng [preflight_check.py](scripts/preflight_check.py) khi cần chạy riêng khâu Python/TypeScript/secrets.
