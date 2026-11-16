# Dùng Codex và Antigravity trên máy bạn

## 1. Phân biệt hai CLI

Đã kiểm tra cục bộ: Codex 0.169.0; Antigravity agy.exe 1.5.8 ở đầu phiên, 1.5.9 ở lần doctor cuối.
CLI là chương trình gọi bằng lệnh; không phải model và không bảo đảm đã đăng nhập.
Kiểm tra lại bằng python -B tools/doctor.py khi máy hoặc phiên bản thay đổi.

Máy này tìm được Codex qua codex.cmd. Antigravity có thể chưa ở PATH, dùng:

    & "$env:USERPROFILE\.gemini\bin\agy.exe" --version

Không cần chỉnh PATH để dùng công cụ agent_exchange; nó tự tìm vị trí này.

## 2. Bắt đầu bằng hai terminal tương tác

Mở hai terminal trong cùng thư mục dự án.

Terminal A:

    codex

Nhập: "Đọc AGENTS.md và tasks/TOOLKIT-REVIEW.md. Lập kế hoạch, ghi phạm vi và tiêu chí; chưa sửa code triển khai."

Terminal B:

    & "$env:USERPROFILE\.gemini\bin\agy.exe" --sandbox

Nhập: "Đọc AGENTS.md và bản bàn giao từ Codex. Chỉ thực hiện task đã giao; chạy kiểm tra và ghi kết quả thật."

Nếu chưa đăng nhập, dùng luồng đăng nhập chính thức do CLI hiển thị. Không gửi token hoặc nội dung auth.json cho agent.
Khi B xong, A review diff và bằng chứng. Nếu cần sửa, B nhận nhận xét đã xác minh.
Giữ một bên sửa cùng tệp tại một thời điểm. Không bật bỏ qua mọi quyền để giải quyết lỗi.

## 3. Gửi tệp qua công cụ nối CLI

Công cụ agent_exchange không chạy AI cho đến khi có --execute.
Mỗi lệnh thực hiện đúng một lượt; không lặp vô hạn, không tự xác nhận nghiệm thu.

Codex lập kế hoạch:

    python -B tools/agent_exchange.py --agent codex --mode plan --task tasks/TOOLKIT-IMPROVE-001.md --context docs/PRD.md --execute

Lệnh in một run_dir. Mở response.md tại đó, kiểm tra kế hoạch rồi chuyển tệp đó cho Antigravity:

    python -B tools/agent_exchange.py --agent antigravity --mode implement --task tasks/TOOLKIT-IMPROVE-001.md --context .runs/TEN-LUOT-CODEX/response.md --execute

Thay TEN-LUOT-CODEX bằng thư mục thực được in ra; đây là tên minh họa, không phải thư mục có sẵn.
Implement dùng auto và sandbox, vẫn chịu chính sách của Antigravity; có thao tác sẽ bị từ chối khi headless không thể xin duyệt.
Nếu bị chặn, dùng terminal tương tác để xem và duyệt đúng hành động cần thiết.

Codex review:

    python -B tools/agent_exchange.py --agent codex --mode review --task tasks/TOOLKIT-REVIEW.md --context docs/AGENT-FEEDBACK.md --execute

Chỉ chạy lệnh cuối khi docs/AGENT-FEEDBACK.md đã được tạo. Có thể chuyển thêm response.md của Antigravity bằng --context lặp lại.
Không dùng --continue một cách mù quáng: công cụ này chủ động dùng artifacts chỉ định để tránh nhầm phiên.

## 4. Đọc kết quả

- prompt.md: nội dung đã gửi, gồm các context được chọn.
- stdout.log/stderr.log: đầu ra và chẩn đoán, nằm trong .runs/ được Git bỏ qua.
- response.md: nội dung agent trả lời nếu có.
- result.json: exit_code, trạng thái, thông tin lượt nếu có; verified luôn false.

Với Antigravity, công cụ yêu cầu một final result SUCCESS, có response, không kết thúc sớm hoặc có dấu hiệu soft-denial.
Exit 0 một mình không chứng minh tác vụ đã làm xong. Vẫn đọc câu trả lời, kiểm tệp và chạy test.
Timeout mặc định 120 giây, cho phép 30–600 giây. Không tự retry; mỗi lần gọi có thể dùng hạn mức của tài khoản.
Với kiểm tra đường truyền ngắn, thêm --effort low cho Antigravity; mặc định medium. Codex giữ thiết lập reasoning của tài khoản.
Giới hạn thời gian không phải giới hạn cứng token/chi phí do nhà cung cấp thực thi.

## 5. Dữ liệu và quyền

Chỉ gửi task/context nằm trong dự án. Công cụ từ chối .env, auth.json, key và các thư mục credentials phổ biến.
Kiểm tra mẫu secret chỉ nhận một số dạng quen thuộc; không thay thế việc người dùng kiểm tra context.
Plan/review dùng Codex read-only hoặc Antigravity plan; môi trường ngoài cùng vẫn quyết định quyền hệ thống.
Ứng dụng CLI có thể cần ghi cache/state ở hồ sơ người dùng và gọi backend. Nếu sandbox của phiên này chặn, phải duyệt đúng lệnh; công cụ không tự mở quyền toàn máy.
Lệnh triển khai, commit/push hoặc dịch vụ có phí khác chỉ làm khi nhiệm vụ và người dùng đã cho phép.

## Nguồn
- [OpenAI CLI reference](https://learn.chatgpt.com/docs/cli/reference)
- [Antigravity headless và giao thức stream-json](https://antigravity.google/docs/cli/headless/)
- [Antigravity permissions](https://antigravity.google/docs/permissions)
