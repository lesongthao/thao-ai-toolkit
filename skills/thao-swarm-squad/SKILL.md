---
name: thao-swarm-squad
description: "Điều phối đội hình /swarm gốc của Antigravity theo chuyên môn gọn 12 kỹ năng: chia worker độc lập tệp (workspace share) và chuẩn hóa bản tin Nhật Ký Phối Hợp."
---

# Điều Phối Đội Quân `/swarm` Chuẩn Kỹ Thuật (`thao-swarm-squad`)

Chỉ kích hoạt kỹ năng này khi người dùng chủ động gọi lệnh `/swarm` (hoặc yêu cầu tổ chức đội tác tử song song trên Bảng tin Swarm). Ngoài phiên `/swarm`, không tự gọi công cụ `swarm`.

## 1. Nguyên Tắc Chia Đội Hình Tinh Gọn
- **Bài toán 2 mô-đun:** Chỉ tuyển **2 worker** chuyên trách + Điều phối viên tự nghiệm thu tích hợp.
- **Bài toán 3–5 mô-đun độc lập:** Tuyển worker theo đúng chuyên môn và thêm 1 worker `medic` (nạp `swarm_monitor`) canh tiến độ:
  - `py-spec` / `py-backend`: Gắn `super-backend-api`, `thao-context-harness` (`workspace: "share"`).
  - `web-ui`: Gắn `super-frontend-ui` (`workspace: "share"`).
  - `embedded-cv`: Gắn `super-embedded-firmware`, `super-cv-edge-ai` (`workspace: "share"`).
  - `qa-sec`: Gắn `thao-qa` (`workspace: "inherit"` khi chỉ đọc/kiểm chứng).
- **Ranh giới tệp độc quyền:** Trong `brief` giao cho từng worker, ghi rõ danh sách tệp được phép sửa (`write_paths`), tiêu chí hoàn thành và giới hạn khuyến nghị `<= 300` / tối đa `500 dòng/tệp Python` (miễn cho `tests/`). Hai worker không bao giờ sửa chung một tệp.

## 2. Chuẩn Hóa Bản Tin Tiếng Việt
- `[GIAO VIỆC] @<tên-worker>: <mục tiêu ngắn + phạm vi tệp>`
- `[BÁO CÁO] @coordinator: <kết quả thực thi + lệnh kiểm thử đã chạy>`
- `[HOÀN TẤT] @coordinator: <tóm tắt bàn giao sẵn sàng ghép nhánh>`
- `[ĐỔI MODEL] @<tên-worker>: <lý do hết hạn mức/503 và model thay thế>`
