# Cẩm Nang Kiểm Toán Giao Diện Chuẩn Vercel & Khả Năng Tiếp Cận (WCAG 2.2 AA)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) · [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/e59ff376a41f7ca47b7541ad5c116495cbade3ee)

---

## 1. Phân Tầng Ưu Tiên Khi Kiểm Toán Giao Diện (`P0 -> P3`)

Khi rà soát bất kỳ trang Web/App nào, xử lý lần lượt theo thứ tự ưu tiên từ nghiêm trọng nhất xuống tinh chỉnh thẩm mỹ:

| Cấp độ | Hạng mục kiểm tra | Tiêu chuẩn bắt buộc đạt (Pass Criteria) |
| :---: | :--- | :--- |
| **`P0`** *(Chặn phát hành)* | **Ngữ nghĩa tương tác & Bàn phím** | Mọi nút bấm dùng `<button>`, liên kết chuyển trang dùng `<a>` (cấm `<div onClick>`); nút chỉ có icon bắt buộc có `aria-label`; không khóa zoom di động (`user-scalable=no`). |
| **`P1`** *(Nghiêm trọng)* | **Tiêu điểm Focus, Biểu mẫu & Trạng thái** | Có vòng sáng `focus-visible:ring-2` rõ nét; mọi `<input>` có `<label htmlFor>`; báo lỗi đặt ngay sát dưới ô nhập và tự đưa con trỏ tới ô lỗi đầu tiên. |
| **`P2`** *(Chất lượng cao)* | **Chữ số, Chống tràn chữ & Hiệu năng** | Bật `tabular-nums` cho cột số; thẻ Flex chứa chữ dài có `min-w-0` + `truncate`; ảnh `<img>` khai báo rõ `width` & `height`; không dùng `transition-all`. |
| **`P3`** *(Độ tinh xảo)* | **Vi văn bản (*Microcopy*) & Đồng bộ URL** | Nút bấm ghi động từ cụ thể (*"Lưu ngưỡng điện áp"* thay vì *"Tiếp tục"*); bộ lọc/tab đồng bộ lên tham số URL (`?tab=alerts&severity=high`) để tải lại trang không mất trạng thái. |

---

## 2. Mười Quy Tắc Kỹ Thuật Tinh Tế Tạo Nên Giao Diện "Đắt Giá"

1. **Chữ số thẳng cột tuyệt đối (`tabular-nums`):**
   Trong bảng giá, bộ đếm thời gian, bảng chấm điểm AI hoặc thông số cảm biến, luôn gắn lớp `tabular-nums` để chữ số `1` và chữ số `8` có cùng độ rộng ngang — khi số nhảy liên tục, cả dòng chữ không bị rung giật ngang.
2. **Chống vỡ khung khi tên tệp hoặc chuỗi dữ liệu quá dài (`min-w-0`):**
   Trong bố cục `flex`, phần tử con mặc định có `min-width: auto` nên chữ dài sẽ đâm thủng thẻ cha! Luôn bọc khối văn bản bằng `<div className="min-w-0 flex-1">` kết hợp `<p className="truncate">` hoặc `line-clamp-2`.
3. **Biểu mẫu thân thiện tối đa với người dùng:**
   - Không bao giờ chặn thao tác dán (`onPaste` + `preventDefault`) kể cả ở ô mật khẩu hay mã xác thực.
   - Tắt gạch đỏ kiểm tra chính tả cho ô mã thiết bị, email, khóa API (`spellCheck={false}` `autoCorrect="off"`).
   - Giữ nút *Gửi* khả dụng cho tới lúc bấm; khi đang gửi thì hiện biểu tượng xoay và đổi nhãn thành *"Đang lưu…"* (dùng ký tự ba chấm đơn `…`).
4. **Chuyển động mượt trên GPU & tôn trọng người nhạy cảm chuyển động:**
   - Chỉ tạo hiệu ứng trên `transform` và `opacity`; tránh làm hiệu ứng trên `width`, `height`, `top`, `left` gây tính toán lại bố cục (*Layout Thrashing*).
   - Luôn hỗ trợ `motion-reduce:transition-none motion-reduce:animate-none` cho người dùng bật chế độ giảm chuyển động trên hệ điều hành.
5. **Danh sách lớn trên 50 dòng:**
   Sử dụng phân trang rõ ràng hoặc ảo hóa danh sách (*Virtualization*) / `content-visibility: auto` để cuộn mượt 60 khung hình/giây.

---

## 3. Sáu Trạng Thái Bắt Buộc Của Mọi Khung Dữ Liệu Thực Chiến

Không một màn hình nào chỉ có mỗi trạng thái "Đẹp như mơ khi đủ dữ liệu". Trước khi kết thúc viết giao diện, hãy tự hỏi đã có đủ 6 trạng thái sau chưa:
1. **Đang tải lần đầu (*Skeleton Loading*):** Khung xám giữ sẵn đúng chiều cao thật để khi dữ liệu về không bị giật tụt trang (*CLS = 0*).
2. **Chưa có dữ liệu (*Empty State*):** Câu giải thích ngắn gọn + 1 nút hành động gợi ý tiếp theo (ví dụ: *"Chưa có thiết bị nào kết nối — Bấm để xem hướng dẫn cấu hình MQTT"*).
3. **Có dữ liệu chuẩn (*Populated State*):** Hiển thị rõ ràng, phân trang/lọc mượt.
4. **Dữ liệu cực biên (*Edge Content*):** Tên dài 200 ký tự, số `0`, giá trị âm, mảng 1.000 phần tử không làm vỡ cột.
5. **Mất kết nối mạng / Máy chủ chậm (*Offline / Reconnecting Banner*):** Thanh thông báo mảnh ở đầu màn hình báo đang tự kết nối lại mà không xóa trắng dữ liệu đang xem.
6. **Lỗi thực thi (*Actionable Error*):** Nêu rõ *chuyện gì vừa xảy ra* và *người dùng nên bấm gì tiếp theo* (kèm nút *"Thử lại"*).
