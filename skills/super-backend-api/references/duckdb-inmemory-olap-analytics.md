# Cẩm Nang Phân Tích Dữ Liệu Bảng Siêu Tốc Bằng DuckDB

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **DuckDB (SQLite dành cho phân tích dữ liệu lớn - OLAP):** Động cơ cơ sở dữ liệu phân tích dạng cột (Columnar Database) nhúng trực tiếp trong bộ nhớ RAM, cho phép truy vấn hàng chục triệu bản ghi dữ liệu chỉ trong vài mili-giây mà không cần dựng cụm server phức tạp.
- **Ẩn dụ đời sống:** SQLite lưu dữ liệu theo từng hàng (tốt cho việc thêm xóa từng xe một cách nhanh chóng); DuckDB lưu dữ liệu theo từng cột: khi cần tính "trung bình thời gian đỗ của 1 triệu lượt xe", DuckDB chỉ quét đúng duy nhất cột thời gian mà không cần đọc tên xe, biển số hay ảnh chụp, giúp tốc độ nhanh gấp 100 lần.

## 2. So Sánh Kiến Trúc Hàng vs Cột (Row-based vs Columnar)
```text
Lưu trữ theo Hàng (Postgres / SQLite):
[ID=1, Biển='29A-1234', Giờ=2.5h] [ID=2, Biển='30E-5678', Giờ=1.2h] -> Quét cả khối!

Lưu trữ theo Cột (DuckDB OLAP):
Cột ID:   [1, 2, 3...]
Cột Biển: ['29A-1234', '30E-5678'...]
Cột Giờ:  [2.5, 1.2, 4.0...] -> Chỉ đọc đúng mảng số này trực tiếp vào CPU Vector SIMD!
```

## 3. Mẫu Truy Vấn Dữ Liệu Lớn Trực Tiếp Tệp Parquet Bằng Python DuckDB
```python
import duckdb

def analyze_parking_trends(parquet_path: str) -> dict[str, float]:
    """
    Phân tích xu hướng thời gian đỗ xe trung bình từ hàng triệu bản ghi Parquet.
    """
    connection = duckdb.connect()
    
    # DuckDB đọc trực tiếp tệp Parquet mà không cần nạp vào bộ nhớ trước
    query = f"""
    SELECT 
        AVG(duration_hours) AS avg_duration,
        MAX(duration_hours) AS max_duration,
        COUNT(*) AS total_records
    FROM read_parquet('{parquet_path}')
    WHERE status = 'COMPLETED'
    """
    result = connection.execute(query).fetchone()
    return {
        "avg_duration_hours": float(result[0]),
        "max_duration_hours": float(result[1]),
        "total_vehicles": int(result[2])
    }
```

## 4. Tiêu Chuẩn Thực Chiến Dành Cho Kỹ Sư Dữ Liệu
- Kết hợp định dạng Apache Parquet với DuckDB để đạt tốc độ nén dữ liệu giảm 80% dung lượng đĩa cứng.
- Tận dụng chuẩn Apache Arrow để chuyển giao dữ liệu từ DuckDB sang PyTorch/Pandas mà không phải sao chép bộ nhớ (Zero-copy Memory Transfer).\n
