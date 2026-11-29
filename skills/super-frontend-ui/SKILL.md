---
name: super-frontend-ui
description: "Thiết kế & kiểm toán giao diện chuẩn thương mại: cài 1 trong 4 CSS Preset (Linear Dark / Stripe Editorial / Industrial Ops / Showcase Concierge), khóa phông tiếng Việt + tabular-nums, triệt dấu câu/pill AI Slop, WCAG AA, Electron ABI và kiểm tra thị giác."
---

# Thiết Kế Giao Diện Chuẩn Thương Mại (`super-frontend-ui`)

1. **Neo chuẩn thương mại & Cài CSS Preset thay vì tự pha màu:** Chốt 1 tác vụ trọng tâm, bám ảnh mẫu của anh Thao (hoặc chọn 1 trong 4 bộ token dựng sẵn `linear-dark`, `stripe-editorial`, `industrial-ops`, `showcase-concierge` bằng `tk.py ui install --preset ... --dest <tep.css> --apply`), và tuyệt đối không viết CSS vá đè nhiều tầng (`v15`/`v16` + `!important`).
2. **Triệt "mùi chữ, dấu câu & hộp chồng hộp" (Anti-AI Microcopy & Flat Layout):**
   - Khóa phông tiếng Việt (`Plus Jakarta Sans` / `Be Vietnam Pro` / `Inter` + `JetBrains Mono` bật `tabular-nums`, nhúng `.woff2` offline cho Electron).
   - Viết chữ thường đầu câu (*Sentence case*), cấm dùng dấu gạch ngang dài (`—`, `–`), chuỗi dấu chấm nối (`·` / `•`), chuỗi rỗng `'---'`, ký tự Unicode giả icon (`☀ ↻ ▶ ⚡`) và cảnh báo IN HOA toàn bộ.
   - Thay thẻ bo viền chồng thẻ (*Card & Pill Soup*) bằng 1 chỉ số chính đứng thoáng + dải KPI ngăn bởi đường kẻ mảnh `1px` + chấm tròn trạng thái `6px` + bảng dữ liệu phẳng căn lề phải cột số (với AI Demo/Concierge có thể dùng bộ khung `showcase-concierge`: Hero scrim + Floating Dock + Workspace 2 cột).
3. **Đủ 6 trạng thái & Tương tác WCAG AA:** Tải dữ liệu (*Skeleton*), rỗng có hướng dẫn, có dữ liệu, cực biên dài, mất kết nối, và lỗi kèm nút thử lại; dùng `<button type="button">` + vòng `focus-visible`. Với desktop Electron/Playwright, xem [Electron SQLite ABI & Playwright Sniffer](references/electron-sqlite-abi-and-playwright-sniffer.md).
4. **Kiểm toán mã UI + Soi ảnh thật (`1440x900`) trước khi bàn giao:** Chạy bộ kiểm tra tự động kết hợp kiểm tra trực quan 7 điểm trên trình duyệt thật:

```powershell
python -X utf8 -B skills/super-frontend-ui/scripts/ui_slop_audit.py audit --root <duong_dan_du_an>
```

## Tham khảo theo nhu cầu

- [Bộ CSS Preset Thương Mại & Kiểm Tra Trực Quan 7 Điểm](references/commercial-ui-presets-and-visual-critique.md)
- [Mẫu Kiến Trúc AI Concierge Showcase & Demo Web UI Python Thuần](references/concierge-showcase-demo-patterns.md)
- [Hệ Thống Thiết Kế Anti-Slop, Microcopy Tiếng Việt & OKLCH](references/anti-slop-design-system.md)
- [Kiểm Toán Giao Diện Vercel & Accessibility](references/vercel-accessibility-and-ux-audit.md)
- [Electron SQLite ABI & Playwright Sniffer](references/electron-sqlite-abi-and-playwright-sniffer.md)
- [Trạng Thái Giao Diện Giám Sát & Cảnh Báo](references/monitor-ui.md)
- [Dashboard Telemetry & HMI/SCADA ISA-101](references/realtime-dashboard-telemetry-ui.md)
- [Giao Diện AI Chat, Citation Drawer & Eval Scorecard](references/ai-rag-agent-and-eval-ui-patterns.md)
- [Lưới Camera AI & Bounding-Box Canvas 60fps](references/computer-vision-camera-grid-ui.md)
- [Chuẩn Hóa Giao Diện Streamlit & Gradio](references/python-streamlit-gradio-clean-ui.md)
