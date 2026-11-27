---
name: thao-swarm-squad
description: "Điều phối đội hình /swarm và hợp tác PR nhiều thành viên (P-036, FourAE): chia worker độc quyền tệp (workspace share), đóng băng hợp đồng dùng chung và chuẩn hóa bản tin Nhật Ký Phối Hợp."
---

# Điều Phối Đội Quân `/swarm` & Cộng Tác Nhóm (`thao-swarm-squad`)

Chỉ kích hoạt công cụ `swarm` khi người dùng chủ động gọi lệnh `/swarm`. Quy trình phân ranh giới tệp và gộp nhánh PR áp dụng cho mọi dự án nhóm nhiều thành viên (`P-036`, `FourAE`). Xem thêm [quy chuẩn sở hữu tệp & gộp PR đa thành viên](references/multi-member-file-ownership-and-pr-merge.md).

## 1. Nguyên Tắc Chia Đội Hình Tinh Gọn
- **Bài toán 2 mô-đun:** Chỉ tuyển **2 worker** chuyên trách + Điều phối viên tự nghiệm thu tích hợp.
- **Bài toán 3–5 mô-đun độc lập:** Tuyển worker theo đúng chuyên môn và thêm 1 worker `medic` (nạp `swarm_monitor`) canh tiến độ:
  - `py-spec` / `py-backend`: Gắn `super-backend-api`, `thao-context-harness` (`workspace: "share"`).
  - `web-ui`: Gắn `super-frontend-ui` (`workspace: "share"`).
  - `embedded-cv`: Gắn `super-embedded-firmware`, `super-cv-edge-ai`, `super-quant-ml` (`workspace: "share"`).
  - `qa-sec`: Gắn `thao-qa` (`workspace: "inherit"` khi chỉ đọc/kiểm chứng).
- **Ranh giới tệp độc quyền:** Trong `brief`, ghi rõ `write_paths` và giới hạn `<= 400` khuyến nghị / `600` chặn cứng (hàm `<= 60` dòng, miễn `tests/`). Hai worker không bao giờ sửa chung một tệp.

## 2. Chuẩn Hóa Bản Tin Tiếng Việt
- `[GIAO VIỆC] @<tên-worker>: <mục tiêu ngắn + phạm vi tệp>`
- `[BÁO CÁO] @coordinator: <kết quả thực thi + lệnh kiểm thử đã chạy>`
- `[HOÀN TẤT] @coordinator: <tóm tắt bàn giao sẵn sàng ghép nhánh>`
- `[ĐỔI MODEL] @<tên-worker>: <lý do hết hạn mức/503 và model thay thế>`
