# Hệ Thống Thiết Kế Anti-Slop, Microcopy Tiếng Việt & Clean Bright OKLCH

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Anthropic frontend-design](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/frontend-design) · [Impeccable Design](https://github.com/pbakaus/impeccable/tree/d41d9860b0094dcb68030657da63461212835aaa) · [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/e59ff376a41f7ca47b7541ad5c116495cbade3ee) · [shadcn/ui](https://github.com/shadcn-ui/ui/tree/968d8cb9dc42ae5d52e8fd356cf84596ec832a26)

---

## 1. Quy Trình Thiết Kế 2 Lượt & Kỷ Luật 1 Nguồn Token

Trước khi viết JSX/HTML/CSS, chốt nhanh 4 điểm và **chỉ dùng 1 tệp token duy nhất** (từ [assets/](../assets/linear-dark.css) hoặc `tokens.css` của dự án, cấm tạo thêm tệp vá chồng `!important`):
1. **Nhiệm vụ trọng tâm trong 3 giây đầu:** Người dùng cần đọc con số nào hoặc bấm nút nào trước tiên?
2. **Hệ màu tối giản (tối đa 1 màu nhấn chính):** Nền trung tính sạch, phân tách bằng khoảng trắng hoặc viền mảnh `1px`, chỉ tô màu trạng thái (`emerald` / `amber` / `rose`) khi thực sự có sự kiện hoặc cảnh báo.
3. **Bố cục phẳng thương mại (*Flat Surface & Hairline Strip*):** Thay dãy 4 thẻ bo góc lồng viền bằng 1 khu vực chỉ số chính đứng thoáng + dải chỉ số phụ chia bởi viền dọc `1px` + bảng dữ liệu phẳng căn lề phải cột số.
4. **Sơ đồ khung tỷ lệ:** Vẽ nhanh phân vùng (ví dụ `Sidebar 220px | Vùng chính 1fr`) trước khi chia chi tiết.

---

## 2. Luật Chống "Mùi Chữ, Dấu Câu & Hộp Chồng Hộp" AI Slop

| Thói quen "sặc mùi AI" (Bị script chặn) | Cách viết chuẩn sản phẩm thương mại (Linear / Stripe) |
| :--- | :--- |
| Nhét dấu gạch ngang dài `—` hoặc `–` trong tiêu đề, tooltip, ô trạng thái | Tách câu ngắn bằng dấu phẩy, ngoặc đơn, hoặc xuống dòng phụ riêng |
| Nối 3–4 ý trên cùng dòng bằng dấu chấm (`A · B · C` hoặc `X • Y • Z`) | Đặt vào các cột bảng tách biệt hoặc hiển thị tối đa 1 thông số phụ |
| Hiện `'---'` làm giá trị rỗng hoặc gắn icon Unicode (`☀`, `↻`, `▶`, `⚡`, `✨`) | Hiển thị `"Chưa có dữ liệu"` (nhạt vừa `fg-muted`) và dùng bộ icon vector mảnh đồng nhất (`Lucide 16px`) |
| Viết IN HOA TOÀN BỘ hàng loạt nhãn nhỏ (`JACKPOT CHÍNH`, `BẮT ĐẦU TẤT CẢ`) | Dùng chữ thường đầu câu (*Sentence case*): `"Jackpot chính"`, `"Bắt đầu tất cả"` |
| Bọc thẻ trong thẻ: `card > hero-bay > badge > pill` với viền phát sáng neon | Chỉ số đứng trực diện trên nền phẳng; trạng thái chỉ dùng chấm tròn `6px` + chữ thường |
| Đè CSS qua nhiều phiên bản bằng `radial-gradient`, `text-shadow rgba` và `!important` | Khóa đúng 1 tệp CSS Preset gốc (`linear-dark`, `stripe-editorial`, `industrial-ops`) |

---

## 3. Phông Chữ Tiếng Việt Sắc Nét (Web & Electron Offline `.woff2`)

Trên Windows, giao diện rơi về `Segoe UI` hoặc `Arial` khiến chữ in đậm có dấu tiếng Việt (`Ắ, Ặ, Ể, Ỗ, Ự`) bị dày bệt và mất nét sang. Bắt buộc khóa phông ở đầu `--font-sans` và `--font-mono`:
- **Phông chữ UI:** `'Plus Jakarta Sans'`, `'Inter'` (cỡ chữ tiêu đề `letter-spacing: -0.02em`, độ đậm hợp lý `500` và `600`, hạn chế lạm dụng `800`).
- **Phông số liệu:** `'JetBrains Mono'`, `'Geist Mono'` đi kèm `font-variant-numeric: tabular-nums;` trên mọi giá tiền, độ trễ `ms`, tỷ lệ `%`, địa chỉ IP.
- **Đóng gói Desktop Electron offline:** Tải file `.woff2` đặt trong `src/renderer/assets/fonts/` và khai báo `@font-face` nội bộ kèm `font-display: swap;` để không phụ thuộc CDN khi chạy offline.

---

## 4. Thang Token Sáng Sạch OKLCH Tham Khảo (`Clean Bright`)

```css
:root {
  --font-sans: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', 'Geist Mono', ui-monospace, monospace;
  --background: oklch(0.985 0.003 248);
  --surface: oklch(1 0 0);
  --border: oklch(0.915 0.008 250);
  --foreground: oklch(0.18 0.015 255);
  --foreground-muted: oklch(0.44 0.016 255);
  --primary: oklch(0.55 0.21 258);
}
```
