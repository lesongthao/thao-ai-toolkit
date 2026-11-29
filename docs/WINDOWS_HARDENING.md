# Kiểm chứng độ ổn định Windows — 29/11/2026

Đã chạy trên Windows với Python 3.12: **118/118 test đạt, 0 lỗi, 0 bỏ qua**. Bổ sung 49 test so với bộ 69 test ban đầu. Các fixture dùng `tempfile.TemporaryDirectory` của thư viện chuẩn, tương đương vai trò của `tmp_path`; bộ nhớ và kho Git thử nghiệm đều nằm trong thư mục tạm.

## Các lỗi đã sửa

| Phạm vi | Lỗi và cách xử lý |
| --- | --- |
| Đường dẫn | Giữ tên có dấu, khoảng trắng đầu tên, BOM và CRLF; nhận cả `/` và `\`; giữ hỗ trợ đường dẫn tuyệt đối nằm trong dự án. Chặn đường dẫn thoát gốc và luồng dữ liệu phụ Windows. |
| Liên kết | Kiểm tra symlink/junction trước khi resolve đường dẫn; không đi xuyên junction khi quét, đóng gói hoặc cài preset UI. |
| Tệp riêng tư | Lọc tên tệp và thư mục riêng tư trước khi mở; Git diff chỉ lấy danh sách tên trước, rồi mới đọc patch/numstat cho đường dẫn được phép. |
| Git diff | Đọc tên tệp bằng bản ghi NUL, xử lý Unicode và tên được Git trích dẫn. Kho chưa có commit dùng cây Git rỗng; trả đúng tên nhánh và thống kê tệp đã stage. |
| Git không khả dụng | Quét tệp có phương án thay thế khi Git thiếu hoặc quá thời gian; các kiểm tra phụ trong preflight không làm văng tiến trình. Mốc diff không hợp lệ trả lỗi rõ ràng. |
| SQLite | Đóng kết nối cả khi khởi tạo lỗi; nâng cấp lược đồ và dựng chỉ mục FTS trong cùng giao dịch. Bản ghi cũ tìm được ngay, sửa/xóa không làm hỏng chỉ mục. |
| Đồng thời | Không chạy lại DDL khi lược đồ đã đủ; đọc được dữ liệu đã commit khi kết nối khác giữ giao dịch ghi. Kiểm thử 12 lần ghi qua 4 luồng. |
| Doctor | Dùng URI SQLite đã mã hóa cho đường dẫn có `#`, `%` và tiếng Việt; đóng kết nối kiểm tra trước khi đổi tên tệp trên Windows. |
| MCP | Kiểm tra phong bì JSON-RPC, kiểu và enum đối số; chuỗi `"false"` không còn bị hiểu thành cờ ghi `true`. RPC sai hoặc mã Python sai cú pháp không làm chết server. |
| CLI | Lỗi đầu vào trả mã thoát 1, JSON khi yêu cầu `--json`; phát hiện khóa trong diff cũng trả mã 1. Khôi phục cách gọi trực tiếp `tk ui --root ...`. |
| Clean | Không xóa thư mục build chứa tệp riêng tư hoặc liên kết; chịu được manifest sai cấu trúc. |
| Môi trường test | Thay `patch.dict(os.environ)` bằng ngữ cảnh chỉ phục hồi khóa đã thay đổi; tránh mất biến giá trị rỗng làm Git báo thiếu `GIT_CONFIG_VALUE_0` trên Windows. |

## Cấu trúc và hiệu năng

- `tools/path_safety.py`: gom kiểm tra đường dẫn và nhận diện tệp riêng tư.
- `tools/git_diff.py`: gom đọc Git, phân tích patch, cây rỗng và chia tham số theo giới hạn lệnh Windows.
- `tools/mcp_validation.py`: kiểm tra RPC và schema hiện có bằng thư viện chuẩn.
- `tk.py` tách định tuyến nghiệp vụ khỏi xử lý lỗi ở điểm vào.
- `search` tái sử dụng văn bản đã đọc để phân tích ký hiệu; test xác nhận mỗi tệp khớp chỉ được đọc một lần.
- Radar thư mục không có dự án con không tạo hoặc mở cơ sở dữ liệu bộ nhớ.
- Toàn bộ tệp logic trong `tools/` và script của các skill dưới 400 dòng; mọi hàm không quá 60 dòng. Không thêm dependency bên ngoài.

## Bằng chứng kiểm thử

| Nhóm | Nội dung đã xác nhận |
| --- | --- |
| CLI | `ws`, `map`, `outline`, `sym`, `diff`, `search`, `ui`, `clean`, `check`, `handoff`; thêm `brief`, các thao tác `mem`, khởi tạo xem trước và các hàm doctor. |
| MCP | Cả 5 tool hiện có, 7 chế độ `repo_map`, khởi tạo RPC, ping, thông báo, JSON lỗi và khả năng xử lý yêu cầu tiếp theo qua Stdio. |
| Hệ thống tệp | Unicode, backslash, BOM/CRLF, tên có khoảng trắng, phạm vi đường dẫn, tệp thiếu, junction Windows thật, cổng chặn symlink. |
| SQLite | Tệp hỏng, rollback khi nâng cấp lỗi, tìm kiếm FTS trên dữ liệu cũ, ghi đồng thời, đọc khi có giao dịch ghi, đổi tên/xóa sau khi đóng kết nối. |
| Kho dự án | Kho trống, chưa khởi tạo Git, Git chưa có commit, đổi tên/xóa tệp, Git thiếu/quá thời gian, manifest sai cấu trúc. |

Độ phủ dòng đo bằng `trace` của Python trong tiến trình chạy unittest:

| Mô-đun | Độ phủ dòng |
| --- | ---: |
| `tk.py` | 95% |
| `toolkit_mcp.py` | 98% |
| `mcp_validation.py` | 100% |
| `git_diff.py` | 98% |
| `git_files.py` | 92% |
| `path_safety.py` | 97% |
| `memory_db.py` | 93% |
| `memory_store.py` | 93% |
| `workspace_hub.py` | 95% |

Các tỷ lệ trên là độ phủ dòng của từng mô-đun, không phải độ phủ nhánh hay tỷ lệ của toàn bộ kho. `trace` không gộp số liệu tiến trình con; các test CLI/Stdio chạy tiến trình thật vẫn được tính trong kết quả 118 test. Khi tài khoản không có quyền tạo symlink, hai test symlink dùng giả lập loại tệp để kiểm tra cổng bảo vệ; test junction chạy trên hệ thống tệp Windows thật.

## Chạy lại

Từ thư mục `2_Toolkit`:

```powershell
python -X utf8 -B -m unittest discover -s tests -v
python -X utf8 -B tools/audit.py --root .
python -X utf8 -B tools/tk.py check --root .
python -X utf8 -B tools/tk.py check --root . --strict
```

Các cổng kiểm tra đạt 0 lỗi, 0 cảnh báo. `sync_skills.py` đã chạy xem trước tới thư mục tạm: 169 thao tác dự kiến, không tạo thư mục đích. Chưa đồng bộ đè lên bản skill đang cài của người dùng.

Tên lệnh, cờ CLI và 5 tool MCP được giữ nguyên. Đầu vào MCP hợp lệ theo schema cũ vẫn hoạt động; đầu vào sai kiểu, thiếu tham số bắt buộc hoặc enum không hợp lệ được báo lỗi. Không cần đổi cấu hình MCP hay cài thêm gói Python.
