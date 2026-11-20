# Game Feel, Chiến Đấu & Âm Thanh Tổng Hợp Web Audio

> Mức kiểm chứng: tổng hợp kinh nghiệm thực chiến Day 12 (Three.js + WebGL2 + Web Audio API); kiểm tra trình duyệt đích trước khi phát hành.

## 1. Nguyên Tắc 3 Kênh Phản Hồi (*Hình Ảnh + Vật Lý + Âm Thanh*)
Mọi thao tác chính của người chơi (vung gậy, tung chiêu, lướt, tiếp đất, tương tác) phải kích hoạt đồng thời 3 phản hồi:
- **Đòn đánh gậy / cận chiến (*Staff Combo*):**
  - Hình ảnh: Tay cầm vũ khí vung theo đường cong (`armR.rotation`), tạo vòng sáng trăng khuyết (`RingGeometry` cộng dồn `AdditiveBlending`), tóe hạt tia lửa (*Sparks*) tại điểm tiếp xúc.
  - Vật lý combo mượt: Tầm đánh hợp lý (`~4.0m`, ưu tiên phía trước hướng mặt `dot >= -0.15`), lực đẩy lùi vừa đủ (`pushLeft` ngắn ~4–5 ticks) để người chơi giữ khoảng cách an toàn mà **vẫn nối tiếp được 3 đòn combo** không bị đuổi hụt hơi.
- **Lướt (*Dash*) & Tiếp Đất (*Landing*):**
  - Sinh **dư ảnh mờ (*Afterimages*)** để lại phía sau trong suốt thời gian lướt, kèm nón sóng gió (`ConeGeometry`).
  - Lúc chân vừa chạm đất sau cú nhảy: phóng ra vòng gợn sóng dưới chân (*Landing Ripple*) và bắn bụi cỏ nhẹ.
- **Thế giới phản ứng theo tiến độ:** Thêm cánh hoa trôi lơ lửng, sao băng định kỳ và thực thể chào mừng (ví dụ đàn hạc giấy bay quanh đảo) khi người chơi đạt ngưỡng thắng; tự động tắt toàn bộ hiệu ứng trang trí nặng khi bật *Reduced Motion* hoặc chế độ Benchmark.

## 2. Thanh Máu 3D & Vòng Đời Hạ Gục – Hồi Sinh Kẻ Địch
- **Thanh máu Sprite Canvas có bộ nhớ đệm (*Cached HP Sprite*):**
  - Tạo 1 `THREE.CanvasTexture` gắn trên `THREE.Sprite` đặt trên đỉnh đầu quái (`depthTest: false` để luôn dễ nhìn).
  - Vẽ thanh nền tối đặc viền vàng với **các đốt máu tách vạch rõ ràng** (ví dụ 3 đốt đỏ ruby rực `#FF476F` nổi bật qua lớp Bloom).
  - Cache `lastHp` trong `userData`: **chỉ gọi `drawShadeHpSprite()` và bật `needsUpdate = true` đúng lúc HP thực sự đổi**, tuyệt đối không vẽ lại Canvas 60 lần/giây.
- **Nhịp hồi sinh chuẩn `simTick`:**
  - Dùng `simTick` (chỉ tăng khi đang chơi, đóng băng lúc Pause) làm đồng hồ hồi sinh (ví dụ `20s = 1200 ticks`).
  - Chọn điểm hồi sinh xa người chơi tối thiểu `10m–12m` (nếu vị trí cũ quá gần) và nhấp nháy `spawning` ~1 giây trước khi quái bắt đầu truy đuổi để người chơi không mất máu oan.

## 3. Âm Thanh Tổng Hợp 100% Web Audio API (*Zero External Audio*)
- **Mở khóa sau tương tác:** Luôn gọi `AudioContext.resume()` bên trong sự kiện click nút bắt đầu chơi hoặc nhấn phím để vượt chính sách chặn tự phát âm của trình duyệt.
- **Nhạc nền & Không gian:** Dùng dao động sóng `sine`/`triangle` qua bộ lọc thông thấp (`BiquadFilterNode`) và hồi âm trễ (`DelayNode` feedback nhẹ) để chơi giai điệu **ngũ cung** tự nhiên theo nhịp chậm thư giãn.
- **Âm thanh môi trường sống (*Reactive Soundscape*):**
  - Tiếng gió rít dùng `White Noise` qua bộ lọc `bandpass` thay đổi tần số và âm lượng theo trạng thái gió thật (`calm` / `warn` / `strong`).
  - Tiếng côn trùng đêm (*Crickets*), tiếng ngân khi đến gần đom đóm, tiếng bước chân lạo xạo trên cỏ chỉ kêu khi nhân vật đang di chuyển trên mặt đất.
