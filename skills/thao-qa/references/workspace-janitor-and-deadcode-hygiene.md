# Dọn Rác Không Gian Làm Việc & Kiểm Toán Mã Thừa 3 Tầng (`tk.py clean`)

> Mức kiểm chứng: tài liệu tham khảo bản 2.4.0. Mặc định lệnh `clean` chỉ quét và báo cáo (`dry-run`), không xóa tệp khi thiếu cờ `--apply`.

## 1. Phân Tầng Dọn Dẹp An Toàn (Không Bao Giờ Chạm Tệp Git Tracked)

Các thư mục đệm và bản dựng thường nằm trong `.gitignore` nên dễ phình lên hàng gigabyte mà người dùng không nhận ra. Mô-đun `tools/janitor.py` kết hợp `tools/deadcode_scan.py` chia đồ thừa làm 3 tầng:

| Tầng (`--tier`) | Đối tượng phát hiện | Cho phép `--apply` xóa? | Ghi chú an toàn |
| :--- | :--- | :---: | :--- |
| `cache` | `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.vite`, `.upgrade-backups`, `.runs`, `.audit`, `*.pyc`, `*.tmp` | Có | Chỉ xóa mục nằm ngoài Git (`git ls-files` rỗng) |
| `build` | `out/`, `dist/`, `build/`, `.next/`, `.nuxt/`, `coverage/` | Có | Giải phóng các gói đóng gói EXE/bundle cũ |
| `dormant` | `.venv/`, `node_modules/`, `.pio/`, `target/` (`>= 5 MB`) thuộc dự án không chạm `>= 14` ngày | Cần thêm `--include-env` | Có thể khôi phục bất cứ lúc nào bằng `uv sync` hoặc `npm ci` |
| `deadcode` | Module mồ côi (`0` lượt import), tệp vá tạm (`*.patch`, `*transform*.mjs`), `HANDOFF_*.md` cũ trùng lặp, gói cài thừa | Không (Chỉ báo cáo) | Giúp dọn nhiễu ngữ cảnh trước khi mở PR hoặc chuyển giao |

## 2. Lệnh Vận Hành Thực Tế

```powershell
# 1. Xem báo cáo toàn diện 3 tầng (100% chỉ đọc, không xóa bất kỳ tệp nào)
python -X utf8 -B tools/tk.py clean --root C:\Users\Thao\AI_Workspace

# 2. Xóa bộ đệm vô hại hoặc thư mục bản dựng out/dist đã xác nhận
python -X utf8 -B tools/tk.py clean --root ../du-an --tier cache --apply
python -X utf8 -B tools/tk.py clean --root ../du-an --tier build --apply

# 3. Chỉ rà soát module mồ côi, tệp vá tạm và thư viện khai báo thừa trong kho
python -X utf8 -B tools/tk.py clean --root ../du-an --tier deadcode
```

## 3. Khóa Bảo Vệ Cứng Trong `tools/janitor.py`
1. **Chống xóa nhầm mã nguồn (`git ls-files` Guard):** Trước khi xóa bất kỳ thư mục hay tệp nào, công cụ gọi `git ls-files` trên đường dẫn đó; nếu có dù chỉ 1 tệp đang được Git theo dõi thì lập tức giữ nguyên và ghi vào danh sách `blocked`.
2. **Chặn xóa sỉ mù quáng:** Cờ `--apply` từ chối chạy chung với `--tier all` hoặc `--tier deadcode`; người dùng phải nêu đích danh tầng `cache`, `build`, hoặc `dormant --include-env`.
3. **Chặn symlink và thư mục nhạy cảm:** Từ chối mọi liên kết tượng trưng (`symlink`/`junction`), `.git`, `.agents`, `vendor` và `.env*`.
