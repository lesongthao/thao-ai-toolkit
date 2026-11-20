# Bằng chứng nghiệm thu

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

Mỗi tiêu chí ghi: thao tác, kết quả mong đợi, kết quả thật, lệnh hoặc artifact và trạng thái.
Trạng thái được dùng: PASS, FAIL, NOT_RUN, BLOCKED_BY_ENVIRONMENT.
Nếu môi trường chặn test, ghi thông báo và phần chưa kiểm chứng; không đổi tên thành PASS.

- Test API xác nhận cảnh báo có quyền hợp lệ, từ chối sai quyền, không tạo xác nhận lặp, giữ trạng thái sau tải lại.
- Test trình duyệt đa khung hình: kiểm chứng ở cả `1280×720` và `1280×640`, đo giao cắt khung HUD (`overlaps === 0`), đối chiếu `source_sha256` khớp giữa báo cáo CLI/headless và báo cáo trình duyệt.
- Nộp bài qua GitHub: phân biệt rõ **Git Tag** và **GitHub Release Asset** (kéo thả vào ô *Attach binaries*, không thả nhầm vào ô mô tả text); gói web tĩnh Vite (`.zip`) mở qua local HTTP server chứ không mở trực tiếp qua `file://`.
- Test trình duyệt dùng dữ liệu giả và cô lập; test camera/AI thực phải có tập video có nhãn và thước đo riêng.
- Không suy ra 100% coverage từ việc toàn bộ test hiện có đều đạt.

Nguồn: [Playwright](https://playwright.dev/docs/best-practices), [pytest](https://docs.pytest.org/en/stable/explanation/goodpractices.html), [Anthropic webapp-testing](https://github.com/anthropics/skills/tree/2c5958ecac7cee2b583967a2c4981d0f4a75c579/skills/webapp-testing).
