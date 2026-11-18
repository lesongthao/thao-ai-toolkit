# Kiến Trúc Giao Diện Lưới Camera AI, Bounding-Box Canvas & Xử Lý Cảnh Báo

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) · [React Managing State](https://react.dev/learn/managing-state)

---

## 1. Năm Nguyên Tắc Cốt Lõi Của Giao Diện Giám Sát Camera Thị Giác Máy Tính

1. **Khóa tỷ lệ khung hình chuẩn (`aspect-video` / `16:9`):**
   Không bao giờ để khung camera bị méo dẹt hoặc nhảy chiều cao khi luồng RTSP/WebRTC đang kết nối. Mọi ô camera bắt buộc đặt trong khung `relative aspect-video bg-slate-900 rounded-xl overflow-hidden border border-slate-200`.
2. **Tách lớp vẽ khung nhận diện `<canvas>` khỏi luồng hình `<video>` / `<img>`:**
   Thay vì bắt máy chủ Python phải đốt CPU vẽ chữ đè cứng vào từng bức ảnh JPEG trước khi truyền đi, hãy truyền luồng hình sạch + gói JSON tọa độ nhẹ (`bbox: [x1, y1, x2, y2]`, `track_id`, `label`, `conf`) qua WebSocket và vẽ lên lớp `<canvas className="absolute inset-0 pointer-events-none w-full h-full" />` ở trình duyệt:
   - Cho phép người dùng **bật/tắt lớp khung nhận diện**, lọc theo ngưỡng tự tin (*Confidence Slider*) hoặc vẽ đa giác vùng cấm (*ROI Polygon*) mượt 60 khung hình/giây!
3. **Phân biệt minh bạch `TRỰC TIẾP (LIVE)` và `ẢNH CHỤP CŨ (SNAPSHOT)`:**
   Tuyệt đối không hiển thị bức ảnh đứng hình từ 2 phút trước với chấm xanh "LIVE". Góc trên trái mỗi ô camera phải hiển thị:
   - Chấm xanh lá + `LIVE · 24 FPS` khi có khung hình mới trong vòng `< 3 giây`.
   - Nhãn vàng Amber `ĐỨNG HÌNH (8s trước)` khi luồng trễ.
   - Nhãn đỏ Rose `MẤT KẾT NỐI RTSP` kèm nút *"Kết nối lại"* khi đứt luồng.
4. **Nhãn Khung Nhận Diện (*Bounding-Box Tag*) Dễ Đọc Trên Mọi Nền Sáng/Tối:**
   Chữ `Xe tải #14 · 94%` vẽ trên `<canvas>` luôn có hộp nền đặc bán trong suốt (`rgba(15, 23, 42, 0.85)`) với chữ trắng đậm `12px JetBrains Mono` để không bị chìm khi xe màu trắng hoặc trời tối.
5. **Ngăn Sự Kiện Có Ảnh Bằng Chứng & Thao Tác Xác Nhận (*Incident Triage Feed*):**
   Cột phải liệt kê các cảnh báo vừa phát hiện (ví dụ: *Đỗ sai vạch, Không đội mũ bảo hộ, Biển số đen*) kèm ảnh cắt nhỏ (*Crop Thumbnail*), thời gian chính xác và 2 nút xác nhận: `Xác nhận đúng` / `Báo nhận diện nhầm (False Positive)` (phục vụ thu thập dữ liệu huấn luyện lại mô hình!).

---

## 2. Mẫu Đồng Bộ Hệ Tọa Độ Chuẩn Hóa `[0..1]` Trên `<canvas>` Không Lệch Khi Đổi Cỡ Màn Hình

Để khung nhận diện không bao giờ lệch vị trí khi người dùng thu phóng cửa sổ trình duyệt, luôn truyền tọa độ chuẩn hóa tương đối `0.0 -> 1.0` từ YOLOv8/v11 sang giao diện:

```tsx
export interface DetectionBox {
  trackId: number;
  label: string;
  confidence: number;
  /** Tọa độ chuẩn hóa [0..1] theo chiều rộng và chiều cao khung hình gốc */
  xMin: number;
  yMin: number;
  xMax: number;
  yMax: number;
  severity: "normal" | "warning" | "critical";
}

export function drawDetections(
  canvas: HTMLCanvasElement,
  boxes: DetectionBox[],
  minConfidence: number,
): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const { width, height } = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
  }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, width, height);

  const strokePalette = {
    normal: "#10b981",
    warning: "#f59e0b",
    critical: "#e11d48",
  };

  for (const box of boxes) {
    if (box.confidence < minConfidence) continue;
    const x = box.xMin * width;
    const y = box.yMin * height;
    const w = (box.xMax - box.xMin) * width;
    const h = (box.yMax - box.yMin) * height;
    const color = strokePalette[box.severity];

    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);

    const caption = `#${box.trackId} ${box.label} ${(box.confidence * 100).toFixed(0)}%`;
    ctx.font = "600 12px monospace";
    const textWidth = ctx.measureText(caption).width;
    const tagY = Math.max(0, y - 22);
    ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
    ctx.fillRect(x, tagY, textWidth + 10, 20);
    ctx.fillStyle = "#f8fafc";
    ctx.fillText(caption, x + 5, tagY + 14);
  }
}
```
