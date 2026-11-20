# Kiểm Thử Trực Quan & Chuẩn Đóng Gói Phát Hành

> Mức kiểm chứng: tổng hợp kinh nghiệm thực chiến Day 12 (Playwright + Vite + Node.js 22+ + GitHub API); đối chiếu yêu cầu từng bài lab trước khi dùng.

## 1. Script Kiểm Thử & Benchmark Chạy "1 Lệnh Ăn Ngay"
Không bắt người chấm hay CI phải tự mở 2 cửa sổ terminal mới chạy được `npm run test:browser` hoặc `node scripts/bench.mjs`:
- Viết hàm tiện ích `ensurePreviewServer(baseUrl)`: thử `fetch(baseUrl)` ngắn; nếu cổng chưa lắng nghe thì tự spawn **`node node_modules/vite/bin/vite.js preview --host 127.0.0.1 --port 5173 --strictPort`** (tránh `shell: true` với `npx` để không rò tiến trình con trên Windows), đợi cổng sẵn sàng rồi tự `child.kill()` trong khối `finally`.
- Khi đo hiệu năng WebGL headless cần bỏ giới hạn VSync của trình duyệt bằng cờ `--disable-gpu-vsync --disable-frame-rate-limit` (trên Windows nếu chưa cài Playwright Chromium thì fallback sang `channel: 'msedge'`).

## 2. Kiểm Toán Chồng Lấn HUD Tự Động (*Bounding-Box Overlap Check*)
Ngoài `1280×720`, luôn đặt thêm kích thước **`1280×640`** (mô phỏng laptop Windows có thanh Taskbar và thanh địa chỉ trình duyệt) trong Playwright, bật cùng lúc *Cheat Badge + Cảnh báo đèn yếu + Toast + Túi đầy* rồi quét giao cắt:

```js
const rects = selectors.map(sel => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0 && getComputedStyle(el).opacity !== '0' ? { sel, r } : null;
}).filter(Boolean);
for (let i = 0; i < rects.length; i++) {
  for (let j = i + 1; j < rects.length; j++) {
    const a = rects[i].r, b = rects[j].r;
    if (a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top) {
      overlaps.push(`${rects[i].sel} <-> ${rects[j].sel}`);
    }
  }
}
```
Yêu cầu bắt buộc: `overlaps.length === 0` và `page_errors.length === 0`, kèm mở xem ảnh chụp trực tiếp (`read_file` trên `.png`).

## 3. Vệ Sinh Phát Hành, Video Demo & Đóng Gói Static Web (`.zip`)
- **Quản lý Video `.mp4` (giới hạn GitHub 100 MB/file):**
  - Nếu video **`< 100 MB`** và `< 5 phút`: đưa vào `docs/demo/demo.mp4` để mở trực tiếp trên repo công khai.
  - Nếu video **`>= 100 MB`**: tuyệt đối **không** commit vào git; nén bằng `ffmpeg` (hoặc Clipchamp) xuống `< 100 MB`, hoặc đính kèm trực tiếp vào **Attach binaries** của GitHub Release `v1.0.0` (nhận tới 2 GB).
- **Cảnh báo bản Web tĩnh Vite (`dist/web` trong `.zip`):**
  - Do Vite tạo thẻ `<script type="module" crossorigin>`, bấm đúp mở qua **`file://`** sẽ bị trình duyệt chặn CORS (hiện chữ thô không CSS/JS).
  - Trong hướng dẫn Release và `README.md`, luôn ghi rõ cổng **`4173`** cho `npm run preview` (khác cổng **`5173`** của `npm run dev`) và hướng dẫn mở gói `.zip` qua server HTTP cục bộ (`python -m http.server 8080` hoặc `npx serve`).
- **Kiểm tra GitHub Public bằng Node `fetch` (thay cho PowerShell dễ treo):**
  - Gọi trực tiếp REST API công khai `api.github.com/repos/<owner>/<repo>` (kèm `AbortSignal.timeout(6000)`) kiểm tra 5 mục: `private === false`, đủ `tags`, Release `v1.0.0` có **`release.assets` thật** (không kéo thả nhầm vào ô text mô tả), GitHub Actions `conclusion === 'success'` và link video `HTTP 200`.
