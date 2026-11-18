---
name: super-frontend-ui
description: "Thiết kế & kiểm toán giao diện đa lĩnh vực chuẩn sản phẩm: quy trình 2 lượt Anti-Slop, hệ màu OKLCH Clean Bright, chuẩn Vercel Accessibility, bảng điều khiển IoT/BMS chuẩn công nghiệp ISA-101, giao diện AI/RAG/Eval, lưới Camera CV và Streamlit/Gradio."
---

# Hệ thống Thiết kế & Kỹ thuật Giao diện Đa Lĩnh Vực (`super-frontend-ui`)

Áp dụng kỹ năng này khi thiết kế mới, nâng cấp thẩm mỹ hoặc kiểm toán giao diện cho Web (React/Next.js/Tailwind/Shadcn), Bảng điều khiển Thiết bị Nhúng/IoT/Ô tô, Ứng dụng AI/RAG/Camera hoặc Giao diện Demo Python (Streamlit/Gradio).

## Quy trình Thiết kế 2 Lượt (Two-Pass Design & Build Loop)

1. **Lượt 1 — Định hình Ngữ cảnh, Token & Phác thảo Bố cục (Trước khi viết code):**
   - Xác định rõ nhiệm vụ số 1 của màn hình (giám sát cảnh báo thời gian thực, tra cứu RAG có dẫn chứng, hay điều khiển phần cứng).
   - Chốt bảng **5–6 Token màu ngữ nghĩa** (ưu tiên phong cách *Clean Bright High-Contrast Slate* hoặc bảng trung tính chuẩn công nghiệp *ISA-101*), cặp phông chữ rõ vai trò (kèm `tabular-nums` cho mọi cột số đo/giá tiền/bộ đếm) và phác thảo khung bố cục ASCII.
   - **Tự phản biện chống "AI Slop":** Loại bỏ ngay các thói quen rập khuôn của AI (nền tím-hồng neon, lạm dụng nhãn chữ hoa nhỏ *ALL-CAPS eyebrow* trên mọi tiêu đề, chia vụn mọi thứ thành hàng chục thẻ giống hệt nhau, đánh số giả `01/02/03` cho các mục không tuần tự).
2. **Lượt 2 — Triển khai Đủ 6 Trạng thái & Kiểm toán Tự động P0–P3:**
   - Cài đặt đầy đủ 6 trạng thái vận hành: *Đang tải (Skeleton)*, *Rỗng (Empty)*, *Có dữ liệu (Live)*, *Dữ liệu cũ/Mất kết nối (Stale/Offline)*, *Đang gửi lệnh (Pending)* và *Lỗi kèm hướng dẫn khắc phục (Actionable Error)*.
   - Chạy công cụ quét lỗi giao diện & khả năng tiếp cận tự động trước khi bàn giao:

```powershell
python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py --root <duong_dan_du_an>
```

## Bản đồ Tài liệu Chuyên sâu Theo Lĩnh Vực Dự Án

- **Hệ màu OKLCH, Thang chữ & Quy chuẩn Diệt "AI Slop":** Đọc [Hệ Thống Thiết Kế Anti-Slop & Clean Bright OKLCH](references/anti-slop-design-system.md).
- **Kiểm toán 45 Quy tắc Vercel Web Interface & Khả năng tiếp cận (WCAG AA):** Đọc [Cẩm Nang Kiểm Toán Giao Diện Chuẩn Vercel & Accessibility](references/vercel-accessibility-and-ux-audit.md).
- **Bảng điều khiển Nhúng, IoT, BMS Pin & Ô tô (Chuẩn công nghiệp ANSI/ISA-101):** Đọc [Thiết Kế HMI/SCADA & Dashboard Telemetry Thời Gian Thực](references/realtime-dashboard-telemetry-ui.md).
- **Giao diện Ứng dụng AI, Agentic RAG, Trích dẫn Nguồn & Bảng chấm Eval:** Đọc [Mẫu Giao Diện AI Chat, Citation Drawer & Eval Scorecard](references/ai-rag-agent-and-eval-ui-patterns.md).
- **Giao diện Thị giác Máy tính, Lưới Camera RTSP & Vẽ Khung Nhận Diện 60fps:** Đọc [Kiến Trúc Giao Diện Lưới Camera AI & Bounding-Box Canvas](references/computer-vision-camera-grid-ui.md).
- **Làm đẹp Ứng dụng Python AI Nhanh (Streamlit, Gradio 5, NiceGUI):** Đọc [Chuẩn Hóa Giao Diện Streamlit & Gradio Chuyên Nghiệp](references/python-streamlit-gradio-clean-ui.md).
- **Công cụ quét tự động lỗi Accessibility, Hiệu năng & AI Slop (`P0–P3`):** Chạy `scripts/ui_slop_audit.py`.
