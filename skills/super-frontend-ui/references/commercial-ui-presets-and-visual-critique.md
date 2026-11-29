# Bộ CSS Preset Thương Mại & Quy Trình Kiểm Tra Trực Quan 7 Điểm

> Mức kiểm chứng: tài liệu tham khảo cho bản 2.3.0. Chạy `tk.py ui audit` trước khi bàn giao bất kỳ giao diện nào.

## 1. Bốn Bộ CSS Preset Dựng Sẵn (Cấm AI Tự Chế Màu Ngoài Hệ)

Thay vì viết lại token màu, viền và bảng biểu từ đầu, cài trực tiếp một trong bốn tệp CSS chuẩn thương mại bằng `tk.py`:

```powershell
python -X utf8 -B tools/tk.py ui presets
python -X utf8 -B tools/tk.py ui install --preset linear-dark --dest src/renderer/tokens.css --apply
```

| Tên Preset | Tệp nguồn nội bộ | Ứng dụng phù hợp | Nguyên tắc bề mặt |
| :--- | :--- | :--- | :--- |
| `linear-dark` | [linear-dark.css](../assets/linear-dark.css) | App Desktop / Công cụ tốc độ cao (`fo4-jackpot-hunter`) | Nền than chì `#0b0d11`, viền mảnh `rgba(255,255,255,0.07)`, 1 màu nhấn `#3b82f6`, không glow |
| `stripe-editorial` | [stripe-editorial.css](../assets/stripe-editorial.css) | Web sản phẩm, bảng tin, học viện (`thao-ai-academy`) | Nền `#f8fafc`, thẻ trắng phẳng `#ffffff`, bóng đổ siêu nhẹ `0.04` |
| `industrial-ops` | [industrial-ops.css](../assets/industrial-ops.css) | Trung tâm Camera AI / Telemetry (`P-036`) | Bề mặt trung tính ISA-101; màu cảnh báo chỉ sáng lên qua `[data-alarm="warn"|"high"]` |
| `showcase-concierge` | [showcase-concierge.css](../assets/showcase-concierge.css) | Web AI Concierge, Du lịch/Dịch vụ & Demo Hackathon (`FourAE`) | Nền sáng chiều sâu `#dde7ee`, Hero scrim + Floating Dock `-72px`, 1 CTA `#d94c1c`, xem thêm [Mẫu Concierge Showcase](concierge-showcase-demo-patterns.md) |

## 2. Neo Mẫu Thiết Kế Thực Tế Trước Khi Sinh Code

Trước khi dựng hoặc đại tu màn hình mới:
1. Nếu anh Thao cung cấp ảnh chụp màn hình tham chiếu (hoặc workspace đã đăng nhập plugin **Mobbin**), đo chính xác độ rộng cột, cỡ chữ H1/KPI/body, khoảng thở và số lớp viền từ mẫu đó.
2. Khi nâng cấp giao diện cũ (có dấu tích nhiều lớp CSS kiểu `v93`, `v15`, `v16`): xóa các luật `!important` vá chồng trước, gom biến màu về đúng 1 tệp `tokens.css`, rồi mới tinh chỉnh từng thành phần.

## 3. Danh Sách Tự Kiểm Tra Trực Quan 7 Điểm Trên Trình Duyệt (`1440x900`)

Sau khi chạy `python -X utf8 -B tools/tk.py ui audit --root <duong_dan_du_an>`, mở màn hình thật bằng Playwright hoặc trình duyệt ở độ phân giải `1440x900` và rà nhanh 7 điểm:
1. **Không khí & Khoảng thở:** Khoảng cách ngoài (`padding`) khu vực chính tối thiểu `24px`, các thành phần không dính sát mép khung.
2. **Độ sâu lớp hợp lý:** Không có hộp nào lồng quá 2 lớp khung viền liên tiếp; các nhóm thông số ưu tiên dùng đường kẻ mảnh `1px` thay cho thẻ bo góc dày đặc.
3. **Thẳng hàng chữ số:** Mọi bảng giá, bộ đếm, độ trễ `ms`, tỷ lệ `%` dùng `tabular-nums` và căn lề phải; khi số nhảy nhanh khung bên cạnh không rung dịch.
4. **Dấu tiếng Việt sắc nét:** Kiểm tra các chữ in đậm có dấu nặng/hỏi/ngã (`Ắ, Ặ, Ể, Ỗ, Ự`) không bị rơi font thô hoặc cắt dấu trên đỉnh chữ.
5. **Câu chữ sạch dấu mùi AI:** Không xuất hiện dấu gạch dài `—` trong nhãn hiển thị, không còn chuỗi `·` nối dài, không có ký tự emoji trang trí và không lạm dụng IN HOA toàn câu.
6. **Kiềm chế màu nhấn:** Trên một khung nhìn, màu đậm nổi bật chỉ tập trung ở 1 nút hành động chính và cảnh báo lỗi thật sự (nếu có).
7. **Tương phản & Bàn phím:** Bấm `Tab` đi hết nút điều khiển thấy rõ vòng `focus-visible`; chữ phụ đọc rõ trên cả nền sáng và nền tối.
