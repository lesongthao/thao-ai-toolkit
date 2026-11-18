# Hệ Thống Thiết Kế Anti-Slop & Bảng Màu Clean Bright OKLCH

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Anthropic frontend-design](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/frontend-design) · [Impeccable Design](https://github.com/pbakaus/impeccable/tree/d41d9860b0094dcb68030657da63461212835aaa) · [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/e59ff376a41f7ca47b7541ad5c116495cbade3ee) · [shadcn/ui](https://github.com/shadcn-ui/ui/tree/968d8cb9dc42ae5d52e8fd356cf84596ec832a26)

---

## 1. Quy Trình Thiết Kế 2 Lượt (Two-Pass Design Discipline)

Trước khi sinh bất kỳ dòng HTML/JSX/CSS nào, bắt buộc chốt nhanh **Bản Kế Hoạch Token 4 Điểm**:
1. **Nhiệm vụ trọng tâm của màn hình:** Người vận hành cần đọc con số nào hoặc bấm nút nào trong 3 giây đầu tiên?
2. **Hệ màu ngữ nghĩa (4–6 Token):** Nền trang (`--bg`), Nền thẻ (`--surface`), Viền mảnh (`--border`), Chữ chính/phụ (`--fg`, `--fg-muted`), 1 màu hành động chính (`--primary`) + 3 màu trạng thái (`normal`, `warning`, `critical`).
3. **Vai trò Phông chữ (*Typographic Scale*):** Tối đa 2 họ phông chữ rõ tính cách (ví dụ: `Plus Jakarta Sans` / `Be Vietnam Pro` hỗ trợ dấu tiếng Việt tuyệt đẹp cho tiêu đề & nội dung + `JetBrains Mono` cho mã thiết bị, địa chỉ IP, số liệu cảm biến).
4. **Sơ đồ Khung Bố Cục (*ASCII Wireframe*):** Vẽ nhanh phân khu tỷ lệ cột (ví dụ `Sidebar 240px | Khung chính 65% | Ngăn bằng chứng 35%`) để kiểm tra sự cân đối trước khi viết mã.

---

## 2. Mười Dấu Hiệu "AI Slop" Cần Triệt Tiêu Ngay Lập Tức

| Thói quen mặc định rẻ tiền của AI (AI Slop) | Chuẩn mực Thiết kế Chuyên nghiệp (Impeccable & Clean Bright) |
| :--- | :--- |
| Phủ gradient tím-hồng-xanh neon (`from-purple-600 to-pink-500`) tràn lan | Nền sáng sạch `bg-slate-50`, thẻ trắng `bg-white`, điểm nhấn đơn sắc `Tech Blue` (`#2563eb`) hoặc `Emerald` (`#059669`) |
| Đặt dòng chữ in hoa nhỏ (*ALL-CAPS Eyebrow*) phía trên **mọi** tiêu đề | Chỉ dùng nhãn phân mục khi thực sự cần phân nhóm tầng thông tin; để tiêu đề `H1/H2` tự nói lên nội dung |
| Băm nhỏ giao diện thành 12 chiếc thẻ bo góc giống hệt nhau (*Card Soup*) | Phân cấp thị giác rõ: khu vực chính rộng thoáng, dùng đường kẻ mảnh `divide-y divide-slate-200/80` thay vì lồng thẻ trong thẻ |
| Dùng biểu tượng cảm xúc (`🚀`, `🔥`, `⚡`) làm icon chức năng | Dùng bộ biểu tượng nét mảnh đồng nhất (`Lucide Icons` `strokeWidth={1.75}` kích thước `16px–20px`) |
| Đánh số trang trí `01 / 02 / 03` cho các tính năng không có thứ tự trước-sau | Chỉ đánh số khi đó thực sự là quy trình tuần tự các bước |
| Cột số liệu nhảy múa lệch hàng mỗi khi giá trị cập nhật (`11.1` so với `88.8`) | Bắt buộc bật `tabular-nums` (`font-variant-numeric: tabular-nums`) trên mọi con số, đồng hồ, giá tiền, điện áp |
| Chữ xám mờ `text-slate-400` trên nền trắng gây mỏi mắt (tương phản `< 3:1`) | Chữ nội dung `text-slate-700`, nhãn phụ tối thiểu `text-slate-600` đạt chuẩn tương phản `WCAG AA >= 4.5:1` |
| Đổi màu đột ngột hoặc lạm dụng `transition-all` làm giật khung trang | Chuyển động có chủ đích `150ms–200ms ease-out` chỉ trên `opacity` và `transform` |

---

## 3. Bộ Token Màu OKLCH Chuẩn "Clean Bright High-Contrast Slate"

Không gian màu **OKLCH** đảm bảo độ sáng cảm nhận (*Perceptual Lightness*) đồng đều giữa các màu trạng thái, giúp mắt kỹ sư trực ca nhiều giờ không bị chói:

```css
:root {
  /* Bề mặt & Khung phân khối sáng rõ */
  --background: oklch(0.985 0.003 248);     /* Slate-50 dịu mắt, không lóa như trắng tinh */
  --surface: oklch(1 0 0);                  /* Thẻ nội dung trắng sắc nét */
  --surface-subtle: oklch(0.968 0.005 248); /* Nền bảng phụ / thanh công cụ */
  --border: oklch(0.915 0.008 250);         /* Viền 1px phân khối rành mạch */

  /* Văn bản tương phản cao (Hỗ trợ tiếng Việt có dấu rõ nét) */
  --foreground: oklch(0.18 0.015 255);      /* Slate-900 đậm chắc */
  --foreground-muted: oklch(0.44 0.016 255);/* Slate-600 đủ độ tương phản > 5.5:1 */

  /* Điểm nhấn thương hiệu & Trạng thái vận hành */
  --primary: oklch(0.55 0.21 258);          /* Tech Blue dứt khoát cho nút CTA chính */
  --primary-fg: oklch(0.99 0 0);
  --status-ok-bg: oklch(0.96 0.04 162);     /* Nền xanh Emerald nhạt */
  --status-ok-fg: oklch(0.37 0.11 162);     /* Chữ xanh Emerald đậm */
  --status-warn-bg: oklch(0.96 0.05 84);    /* Nền vàng Amber nhạt */
  --status-warn-fg: oklch(0.41 0.12 75);    /* Chữ nâu vàng đậm dễ đọc */
  --status-crit-bg: oklch(0.95 0.04 18);    /* Nền đỏ Rose nhạt */
  --status-crit-fg: oklch(0.42 0.16 20);    /* Chữ đỏ đậm cảnh báo khẩn */
}
```

---

## 4. Thang Chữ Tiếng Việt & Nhịp Khoảng Cách (*8pt Spatial Grid*)

- **Phông chữ khuyên dùng cho giao diện tiếng Việt:** `'Be Vietnam Pro'`, `'Plus Jakarta Sans'`, hoặc `'Inter'` (bắt buộc nạp subset `vietnamese` trên Google Fonts để các dấu *ẫ, ệ, ợ, ử* không bị rơi về phông mặc định lệch nét!).
- **Quy mô kích thước rõ tầng bậc:**
  - Tiêu đề trang (`H1`): `24px–28px` (`text-2xl font-bold tracking-tight text-slate-900`).
  - Tiêu đề khu vực (`H2`): `18px` (`text-lg font-semibold text-slate-900`).
  - Số liệu đo chính (*Hero KPI*): `28px–32px` (`text-3xl font-bold tabular-nums tracking-tight`).
  - Nội dung chuẩn & Ô nhập liệu: `14px–16px` (`text-sm` cho bảng điều khiển mật độ cao, `text-base` trên di động để tránh trình duyệt tự phóng to khi bấm vào `<input>`).
- **Kích thước nút bấm tiện dụng:** Chiều cao tối thiểu `40px–44px` (`h-10 px-4` hoặc `h-11 px-5`), khoảng cách giữa hai nút nguy hiểm và nút thường tối thiểu `12px` (`gap-3`).
