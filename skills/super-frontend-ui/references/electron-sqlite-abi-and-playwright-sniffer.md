# Kiến Trúc Desktop Electron, `better-sqlite3` ABI & Playwright Sniffer An Toàn

> Nguồn tham chiếu: [Playwright Best Practices](https://playwright.dev/docs/best-practices) · [Electron Security Guidelines](https://www.electronjs.org/docs/latest/tutorial/security)

## 1. Bẫy Native Module ABI (`better-sqlite3`) trên Windows
Khi dùng chung mã giữa **Node.js chạy Vitest** và **Electron App**, hai môi trường có *ABI Version (Giao diện nhị phân ứng dụng)* khác nhau:
1. **Không rebuild mù khi app đang mở:** Trước khi chạy `npm rebuild` hoặc `electron-rebuild`, kiểm tra tiến trình `electron.exe` đang chạy để tránh lỗi `[WinError 32]` khóa tệp `.node` đang nạp trong RAM.
2. **Tách hai lệnh kiểm thử rõ ràng:** Giữ `vitest run` chạy qua đúng binary Electron (`test:electron` hoặc cấu hình môi trường tách biệt) để bài test DB chạy đúng ABI đóng gói thật, thay vì chạy `pretest` làm hỏng ABI của Electron khi app đang bật.

## 2. Bảo Mật IPC & Tổ Chức Bền Vững Sau Đóng Gói (`Squirrel EXE`)
- Bắt buộc bật `contextIsolation: true`, `nodeIntegration: false`, xác thực mọi tham số IPC giữa Renderer và Main Process bằng **Zod**.
- Với dữ liệu quý của người dùng (*Datasheet*, *Telemetry JSONL*, mô hình đã train): **không chỉ lưu trong thư mục cài đặt dễ bị ghi đè khi cập nhật Squirrel** — sao lưu song song ra `Documents\<AppName>\Datasheet\<eventId>\<YYYY-MM-DD>\` và ghi CSV kèm **UTF-8 BOM (`\ufeff`)** để Excel Windows mở không lỗi dấu tiếng Việt.
- Đảm bảo `.gitignore` chặn tuyệt đối `out/`, `.vite/`, `dist/`, `.env` trước khi chạy `check.py`.

## 3. Cô Lập Trình Duyệt Dò Mạng (*0-Side-Effect Playwright Sniffer*)
- Tuyệt đối không chạy Playwright trực tiếp vào thư mục hồ sơ gốc đang đăng nhập thật (dễ khóa Lockfile của Chrome/Edge hoặc hỏng phiên người dùng).
- **Quy trình 3 bước an toàn:** Đọc read-only thông tin tài khoản/hồ sơ sự kiện → sao chép tối thiểu tệp Cookie/Session cần thiết sang `TemporaryDirectory` → gắn bộ lắng nghe XHR/Fetch + WebSocket để bắt cấu trúc JSON/Socket mà **không gửi bất kỳ thao tác ghi hay lệnh trả phí nào**, xong đóng và dọn thư mục tạm.
