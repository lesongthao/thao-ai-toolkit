# Quy Chuẩn Thiết Kế Giao Diện Web Anti-Slop & Bảng Màu OKLCH

> Nguồn tham chiếu: [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) · [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) · [pbakaus/impeccable](https://github.com/pbakaus/impeccable)  
> Mục tiêu: Xây dựng giao diện đẳng cấp, thanh lịch, tối giản phong cách Linear / Vercel

## 1. Bảng Nhận Diện & Loại Bỏ "AI Slop"

| Lỗi Giao Diện AI Rẻ Tiền (AI Slop) | Chuẩn Mực Cao Cấp (Anti-Slop / Impeccable) |
|:---|:---|
| Background đen bóng kết hợp gradient tím/hồng chói mắt | Nền xám tro trung tính (`bg-zinc-950` hoặc `bg-slate-900`) với ánh sáng tự nhiên |
| Nút bấm viền neon phát sáng (Neon Glow Box-shadow) | Viền siêu mảnh 1px (`border-zinc-800/60`), nút màu đặc (Solid White/Dark) dứt khoát |
| Sử dụng 3-4 phông chữ hỗn loạn trên cùng một trang | Tối đa 2 phông: Phông tiêu đề cá tính (Outfit/Geist) + Phông nội dung dễ đọc (Inter) |
| Khoảng cách nút bấm chen chúc, padding chật hẹp | Khoảng thở rộng rãi (Generous Whitespace), padding tối thiểu `p-4` đến `p-6` |

## 2. Hệ Màu Hiện Đại OKLCH Trong Tailwind CSS
Không gian màu OKLCH giúp các tông màu giữ nguyên độ sáng thị giác trên mọi màn hình:
```css
/* Mẫu định nghĩa màu nền và màu nhấn chuẩn OKLCH */
:root {
  --background: oklch(0.99 0 0);          /* Nền sáng tinh khiết */
  --foreground: oklch(0.14 0.005 285);     /* Chữ xám than đậm dễ đọc */
  --card: oklch(1 0 0);
  --border: oklch(0.92 0.004 286);        /* Viền mỏng trang nhã */
  --accent: oklch(0.62 0.19 250);          /* Màu xanh dương nhận diện */
}

.dark {
  --background: oklch(0.12 0.005 285);     /* Nền tối sâu thẳm không bị đen kịt */
  --foreground: oklch(0.98 0 0);
  --border: oklch(0.24 0.006 285);
  --accent: oklch(0.68 0.16 250);
}
```

## 3. Checklist Kiểm Tra Giao Diện Trước Khi Bàn Giao
1. **Responsive:** Kiểm tra trên 3 kích thước màn hình: Mobile (375px), Tablet (768px), Desktop (1440px).
2. **Focus State:** Nút bấm và ô nhập liệu phải có trạng thái `:focus-visible` rõ ràng phục vụ người dùng phím.
3. **Hierarchy:** Tiêu đề H1 lớn nhất, H2 nhỏ hơn 25%, text nội dung giữ kích thước 14-16px để đọc thoải mái.
