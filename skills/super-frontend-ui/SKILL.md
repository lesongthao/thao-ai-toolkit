---
name: super-frontend-ui
description: "Thiết kế & kiểm toán giao diện web/app đa lĩnh vực: quy trình 2 lượt Anti-Slop, hệ màu OKLCH, chuẩn Vercel Accessibility WCAG AA, lưới camera giám sát, bảng cảnh báo thời gian thực, dashboard IoT/ISA-101, giao diện AI/RAG và Streamlit/Gradio."
---

# Thiết Kế & Kiểm Toán Giao Diện (`super-frontend-ui`)

1. **Lượt 1 (Ngữ cảnh & Bố cục):** Chốt nhiệm vụ số 1 của màn hình, 5–6 *Design Token (Biến màu ngữ nghĩa)* độ tương phản cao, `tabular-nums` cho mọi số đếm/thời gian/giá và loại bỏ thói quen "AI Slop" (gradient tím-hồng neon, lạm dụng nhãn chữ hoa nhỏ, bọc mọi thứ vào card giống nhau).
2. **Lượt 2 (Đủ trạng thái & Kiểm toán tự động):** Cài đủ 6 trạng thái (đang tải, rỗng, có dữ liệu, mất kết nối, đang gửi, lỗi có hướng dẫn); kiểm tra bằng nút `<button>` thật, vòng focus bàn phím, tương phản chữ (không dùng màu làm tín hiệu duy nhất cho cảnh báo).
3. Chạy kiểm toán tự động trước khi bàn giao:

```powershell
python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py --root <duong_dan_du_an>
```

## Tham khảo theo nhu cầu

- [Hệ Thống Thiết Kế Anti-Slop & Clean Bright OKLCH](references/anti-slop-design-system.md)
- [Kiểm Toán Giao Diện Vercel & Accessibility](references/vercel-accessibility-and-ux-audit.md)
- [Trạng Thái Giao Diện Giám Sát & Cảnh Báo](references/monitor-ui.md)
- [Dashboard Telemetry & HMI/SCADA ISA-101](references/realtime-dashboard-telemetry-ui.md)
- [Giao Diện AI Chat, Citation Drawer & Eval Scorecard](references/ai-rag-agent-and-eval-ui-patterns.md)
- [Lưới Camera AI & Bounding-Box Canvas 60fps](references/computer-vision-camera-grid-ui.md)
- [Chuẩn Hóa Giao Diện Streamlit & Gradio](references/python-streamlit-gradio-clean-ui.md)
