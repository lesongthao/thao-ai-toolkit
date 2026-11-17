# Cấu Hình SQLite Tốc Độ Cao Với Chế Độ WAL (Write-Ahead Logging)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Tối ưu hóa cơ sở dữ liệu SQLite trong các dự án bãi đỗ xe thông minh (như đồ án tốt nghiệp của anh Thao) hoặc thiết bị nhúng để có thể ghi nhận diện xe và đọc thống kê cùng một lúc mà không bao giờ bị lỗi khóa tệp *(Database Locked Error)*.

---

## 1. Bản Chất Chế Độ WAL So Với Truyền Thống (Theo Feynman)

- **Chế độ Rollback Journal cũ:** Mỗi khi có thao tác ghi dữ liệu, SQLite khóa cứng toàn bộ tệp cơ sở dữ liệu lại. Nếu camera vừa nhận diện xe đang ghi vào database, cùng lúc nhân viên trực ca mở giao diện xem thống kê $\rightarrow$ Bị văng lỗi `sqlite3.OperationalError: database is locked`!
- **Chế độ WAL (Write-Ahead Logging):** Giống như một **sổ ghi chép tạm**:
  - Khi xe vào, hệ thống viết nhanh giao dịch vào một tệp sổ phụ gọi là `.wal` *(Write-Ahead Log)*.
  - Tệp cơ sở dữ liệu chính vẫn mở thảnh thơi cho mọi người khác đọc dữ liệu thoải mái.
  - Người đọc và người ghi không ai cản trở ai $\rightarrow$ Tốc độ ghi tăng gấp 3 lần và triệt tiêu 100% lỗi khóa tệp!

---

## 2. Mã Mẫu Python: Khởi Tạo Kết Nối SQLite Bật Sẵn Chế Độ WAL

```python
"""Module kết nối SQLite tối ưu hóa đa luồng với chế độ Write-Ahead Logging."""

import sqlite3
from pathlib import Path
from typing import Optional


def get_optimized_sqlite_connection(db_path: str = "smart_parking.db") -> sqlite3.Connection:
    """Tạo kết nối SQLite an toàn với hiệu năng đọc ghi cao nhất.

    Args:
        db_path: Đường dẫn tệp cơ sở dữ liệu SQLite.

    Returns:
        sqlite3.Connection: Đối tượng kết nối đã được tinh chỉnh tham số PRAGMA.
    """
    conn = sqlite3.connect(db_path, timeout=10.0, check_same_thread=False)

    # 1. Kích hoạt chế độ WAL: Cho phép đọc và ghi đồng thời
    conn.execute("PRAGMA journal_mode=WAL;")

    # 2. Chế độ đồng bộ NORMAL: Cân bằng an toàn dữ liệu và tốc độ ghi đĩa
    conn.execute("PRAGMA synchronous=NORMAL;")

    # 3. Tăng kích thước bộ nhớ đệm trang lên 64MB (Khoảng 16000 trang 4KB)
    conn.execute("PRAGMA cache_size=-64000;")

    # 4. Lưu bảng tạm trên RAM thay vì ghi xuống ổ cứng
    conn.execute("PRAGMA temp_store=MEMORY;")

    return conn
```

---

## 3. Quy Tắc Bảo Trì Định Kỳ
Khi chạy liên tục nhiều tháng, tệp `.wal` có thể phình to. Thiết lập lệnh định kỳ gom dữ liệu về file chính *(Checkpoint)*:
```python
conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
```
