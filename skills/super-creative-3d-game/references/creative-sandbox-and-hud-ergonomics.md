# Tách Lõi Sáng Tạo, HUD Chống Chồng Lấn & Sandbox

> Mức kiểm chứng: tổng hợp kinh nghiệm thực chiến Day 12 (TypeScript Strict + HTML/CSS + Three.js); xác minh qua unit tests và Playwright.

## 1. Kiến Trúc "Sáng Tạo Tách Lõi" (*Core vs. Browser Isolation*)
Để vừa tự do sáng tạo cơ chế hay (như đánh 3 gậy hạ quái, `Q` tiêu diệt ngay, hồi sinh 20s, bảng Bí Kíp `F9`), vừa giữ **100% tính tất định và đạt mọi bài chấm tự động (*Test Contract*)**:
- **`src/core/` (Đóng băng theo Contract):** Không import `three`, `node:fs`, `document`, `window`, `Math.random`, `Date.now`. Mọi logic thắng/thua, nhiên liệu, va chạm, snapshot JSONL ở Headless CLI chạy qua duy nhất `createGame` / `step` / `snapshot`.
- **`src/browser/` (Lớp Sáng Tạo & Trải Nghiệm):**
  - Quản lý HP kẻ địch, hàng chờ hồi sinh `20s`, hiệu ứng hạt, âm thanh và Bí Kíp qua các hàm bọc `applyPreStep` / `applyPostStep`.
  - Khi thêm kẻ địch vào hàng chờ hồi sinh trong `combat.ts`, tạm khóa cờ `randomShades` ngay trước `step()` nếu tổng `đang sống + đang chờ hồi sinh >= cap` để lõi không đẻ thêm quái vượt giới hạn.
  - **Công tắc an toàn:** Tắt sạch toàn bộ logic sáng tạo/cheat khi chạy Headless CLI, Soak Test hoặc `?bench=1`.

## 2. Thiết Kế HUD Flexbox Theo Vùng (Chống Đè Chữ 1280×640)
Tuyệt đối **không** rải nhiều khối `position: fixed` hoặc `top: ...px` rời rạc cùng một góc (khi chữ phóng lớn x1.25 hoặc hiển thị trên laptop màn thấp `1280×640` sẽ đè chồng lên nhau):
- **Cột trên trái (`.hud-left` — Flex Column, `gap: 6px`):** Xếp dọc khối Máu/Ngọn Lửa, huy hiệu chế độ (`#cheat-badge`) và hộp Chỉ dẫn ngữ cảnh (`#mission-guide`). Độ cao khối trên có co giãn cũng tự đẩy khối dưới xuống an toàn.
- **Cột giữa trên (`.hud-top-center` — Flex Column):** Chứa Đồng hồ + thanh cảnh báo gió/đèn yếu, còn thông báo `#toast` đặt tách tầng rõ ràng bên dưới (`top: 96px`, nâng lên `120px` khi bật *Large Font*).
- **Dải đáy màn hình tinh gọn:** Túi vật phẩm (`.pouch`) tối đa `20` ô thu gọn chấm `11px` trên **1 hàng ngang duy nhất** (`flex-wrap: nowrap`), trả lại hơn 80% không gian màn hình cho cảnh 3D.
- **Thanh Tab Menu sắc nét:** Trên `.nav-tab`, tránh dùng `transition: all` để khi chuyển Tab tức thì chữ không bị lem màu giữa pha chuyển tiếp; ẩn thanh Tab bằng `body[data-from-pause="true"]` khi mở Cài đặt từ menu Tạm dừng.

## 3. Những Bẫy Phải Tránh Khi Làm "Bí Kíp / Cheat Sandbox (`F9`)"
1. **Lỗi nhấp nháy nhân vật khi bật Bất tử (`godMode`):** Không ép `invuln > 0` trước mỗi frame nếu renderer dùng `invuln` để chớp tàng hình. Thay vào đó, khôi phục máu trong `applyPostStep`, giữ `invuln = 0` và gắn vòng hào quang `god-aura` dưới chân nhân vật.
2. **Bất tử hoàn nhầm tài nguyên kỹ năng:** Chỉ hoàn lại đom đóm/tài nguyên khi trong `events` thực sự có sự kiện bị đánh (`player_hit`), không hoàn lại khi người chơi chủ động bấm `Q` (tốn 3 đom đóm) hay `E` nạp đèn.
3. **Đóng băng quái khóa luôn cú đánh văng:** Khi `freezeShades` đang bật, giữ `state = 'stunned'` nhưng **không ghi đè nếu `sh.pushLeft > 0`** để cú click trái vung gậy vẫn đẩy văng quái mượt mà.
4. **Checkbox cướp tiêu điểm bàn phím (*Focus Trap*):** Ngay trong `input.onchange` của bảng cheat/cài đặt, gọi **`input.blur()`** và trong listener `keydown` chỉ chặn phím tắt khi `HTMLInputElement` là ô nhập văn bản (`!['checkbox', 'range'].includes(e.target.type)`), giúp bấm xong tích là gõ `WASD`/`Q`/`F9` ăn ngay.
5. **Giữ công bằng Xếp Hạng:** Ghi nhận cờ `usedAny` ngay khi bật bất kỳ cheat gameplay nào (trừ ẩn HUD/camera đạo diễn) để khóa ô lưu điểm Leaderboard ở cuối ván.
