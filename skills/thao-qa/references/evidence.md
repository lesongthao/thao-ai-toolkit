# Bằng Chứng Nghiệm Thu Thực Chiến (*Verification & Evidence Contract*)

> Mức kiểm chứng: tài liệu tham khảo, nâng cấp từ thực nghiệm `P-036`, `Day14` và `fo4-jackpot-hunter`.

Mỗi tiêu chí ghi: thao tác, kết quả mong đợi, kết quả thật, lệnh/artifact và trạng thái (`PASS`, `FAIL`, `NOT_RUN`, `BLOCKED_BY_ENVIRONMENT`). Nếu môi trường chặn test, giữ nguyên phần chưa kiểm chứng; không đổi tên thành `PASS`.

## 1. Bẫy Đo Kiểm AI / Streaming & Trình Duyệt Hay Gặp
- **Phân biệt `FA/h` thời gian thực với `FP` theo clip:** Với hệ thống camera liên tục, không báo nhầm tổng số clip dương tính giả thay cho chỉ số **báo động giả theo giờ (`FA/h`)** và luôn đo độ trễ kể từ thời điểm cụm sự kiện xuất hiện lần đầu (*First Cluster Detection*).
- **Trình duyệt có SSE hoặc Prometheus Polling (`Day14` trap):** Khi trang Web mở kết nối `EventSource` SSE hoặc tự làm mới định kỳ (như Dashboard Giám sát / Prometheus `/alerts`), **`page.goto(..., wait_until="networkidle")` sẽ treo tới hết timeout**. Bắt buộc dùng `wait_until="domcontentloaded"` kết hợp chờ đúng *Locator* xuất hiện.
- **Kiểm tra đa khung hình:** Chụp và đo va chạm khung HUD (`overlaps === 0`) ở cả `1280×720` và `1280×640`; đối chiếu `source_sha256` khớp giữa báo cáo CLI và báo cáo giao diện.

## 2. Nghiệm Thu API, Lưu Trữ & Phát Hành GitHub
- Test API xác nhận cảnh báo có quyền hợp lệ, từ chối sai quyền (`401/403`), không tạo xác nhận lặp (*Idempotency*) và giữ đúng trạng thái sau khi khởi động lại dịch vụ.
- Phân biệt rõ **Git Tag** với **GitHub Release Asset** (kéo thả vào ô *Attach binaries*); test trình duyệt dùng dữ liệu cô lập phải ghi tách khỏi số liệu đo mô hình thật trên tập video/dữ liệu có nhãn.
- Kiểm tra tự động trước bàn giao qua `tk.py check --root . --changed` và `eval_gate.py` / `ml_bundle_audit.py`.

Nguồn: [Playwright](https://playwright.dev/docs/best-practices), [pytest](https://docs.pytest.org/en/stable/explanation/goodpractices.html), [Anthropic webapp-testing](https://github.com/anthropics/skills/tree/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/webapp-testing).
