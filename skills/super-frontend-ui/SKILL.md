---
name: super-frontend-ui
description: Thiết kế giao diện web hiện đại chuẩn Anti-Slop, hệ màu OKLCH, Tailwind CSS v4, React 19, Shadcn UI và hiệu ứng chuyển động mượt mà.
---

# Super Skill: Frontend UI & Anti-Slop Design System (Giao Diện Web Đỉnh Cao)

Bộ kỹ năng thiết kế và lập trình giao diện Web Front-end cấp sản xuất:
- Triệt tiêu hoàn toàn lỗi "AI Slop" (những giao diện rẻ tiền, lạm dụng gradient tím/hồng, bóng đổ lòe loẹt do AI sinh bừa bãi).
- Áp dụng hệ màu hiện đại OKLCH đồng đều độ sáng (Perceptual Brightness), typography phân cấp rõ ràng.
- Tối ưu hóa component với React 19, Tailwind CSS v4, Shadcn UI và hiệu ứng chuyển cảnh View Transitions / GSAP.

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi xây dựng giao diện người dùng (Dashboard, Landing Page, SaaS Web App).
- Khi cần chuẩn hóa hệ thống Design System (màu sắc, khoảng cách padding/margin, font chữ).
- Khi cần tối ưu Responsive trên Mobile/Tablet và khả năng tiếp cận (Accessibility WCAG).
- **Từ khóa kích hoạt:** *"thiết kế giao diện"*, *"anti-slop"*, *"hệ màu oklch"*, *"tailwind"*, *"react 19"*, *"shadcn ui"*, *"làm đẹp website"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Quy Tắc Anti-Slop Bất Biến:** CẤM dùng gradient tím-hồng mặc định kiểu AI; CẤM dùng hiệu ứng viền neon sáng chói (glow); ưu tiên nền trung tính (Neutral Grays: Slate/Zinc/Stone).
2. **Hệ Màu OKLCH:** Giữ độ bão hòa màu nền `chroma <= 0.02` để mắt không bị mỏi; chỉ dùng 1 màu nhấn (Accent) duy nhất cho các nút kêu gọi hành động (CTA).
3. **Tái Sử Dụng Thành Phần:** Luôn kiểm tra các component có sẵn trong thư mục `components/ui/` (Shadcn UI) trước khi tạo component mới.

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/anti-slop-design-system.md` | Bộ quy chuẩn thiết kế Anti-Slop, bảng màu OKLCH, chuẩn Clean Bright Slate tươi sáng |
| `references/realtime-dashboard-telemetry-ui.md` | Thiết kế Dashboard giám sát bãi xe, trạm sạc xe VinFast, WebSocket realtime, thẻ tương phản cao |
