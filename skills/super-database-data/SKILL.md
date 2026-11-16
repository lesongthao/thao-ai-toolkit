---
name: super-database-data
description: Thiết kế và quản trị cơ sở dữ liệu chuyên sâu: PostgreSQL 16+, Supabase RLS, Prisma ORM, pgvector hybrid search, Alembic migration an toàn và hàng đợi Redis BullMQ.
---

# Super Skill: Database & Data Architecture (Cơ Sở Dữ Liệu & Hàng Đợi)

Bộ kỹ năng thiết kế, tối ưu hóa và vận hành cơ sở dữ liệu cấp doanh nghiệp:
- Thiết kế sơ đồ quan hệ thực thể (ERD), chuẩn hóa bảng dữ liệu chống trùng lặp (3NF).
- Quản trị PostgreSQL 16+ chuyên sâu: Đánh chỉ mục thông minh (B-tree, GIN, GiST), phân vùng bảng (Partitioning), tối ưu câu truy vấn chậm (Slow Queries).
- Cơ sở dữ liệu đám mây Supabase: Thiết lập chính sách bảo mật tầng hàng (Row Level Security - RLS), kết nối Supavisor connection pooling.
- Tìm kiếm vector kết hợp: Tích hợp extension `pgvector` phục vụ RAG đa năng.
- Quản lý hàng đợi tác vụ nền với Redis và BullMQ: Xử lý email hàng loạt, xử lý video nền, tự động thử lại khi thất bại (Exponential Backoff).

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi cần thiết kế bảng dữ liệu mới hoặc lập migration nâng cấp cấu trúc database.
- Khi cần tối ưu câu truy vấn SQL chạy chậm, phát hiện lỗi N+1 Query.
- Khi cần tích hợp tìm kiếm vector tương đồng trực tiếp trong PostgreSQL bằng `pgvector`.
- **Từ khóa kích hoạt:** *"thiết kế database"*, *"postgresql"*, *"prisma schema"*, *"supabase rls"*, *"pgvector"*, *"hàng đợi redis"*, *"bullmq"*, *"tối ưu truy vấn"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Migration An Toàn Không Khóa Bảng:** Mọi lệnh thay đổi cột/chỉ mục trên production phải chạy ở chế độ `CONCURRENTLY` (ví dụ: `CREATE INDEX CONCURRENTLY`) để không gây nghẽn kết nối người dùng.
2. **Bảo Mật Tầng Hàng (RLS bắt buộc trên Supabase):** Mọi bảng dữ liệu người dùng phải bật RLS (`ALTER TABLE ... ENABLE ROW LEVEL SECURITY`) để ngăn chặn việc người dùng này xem trộm dữ liệu người khác.
3. **Phòng Ngừa Lỗi N+1:** Mọi thao tác truy vấn dữ liệu quan hệ phải sử dụng `JOIN`, `eager loading` hoặc dataloader; không chạy vòng lặp gửi câu query vào database.

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/postgresql-prisma-bullmq.md` | Hướng dẫn tối ưu hóa PostgreSQL, viết schema Prisma chuẩn mực và cấu hình Redis BullMQ |
| `references/sqlite-wal-concurrency-embedded.md` | Cấu hình SQLite chế độ WAL (Write-Ahead Logging), đọc ghi đa luồng bãi xe không khóa tệp |
| `references/chromadb-vector-store-tuning.md` | Quản trị ChromaDB Persistent Client, cấu hình HNSW M/efConstruction và bộ lọc metadata |
| `references/pgvector-hnsw-deepdive-and-tuning.md` | Tối ưu hóa chỉ mục HNSW trên pgvector, căn chỉnh m/ef_construction, phân vùng Partitioning |
| `references/distributed-streaming-kafka-flink.md` | Xử lý dòng dữ liệu phân tán Kafka & Flink, cam kết duy nhất Exactly-Once Semantics, Backpressure |
| `references/data-engineering-airflow-dags.md` | Lập lịch điều phối luồng dữ liệu lớn Apache Airflow DAGs, xử lý luồng ETL tự động |
| `references/duckdb-inmemory-olap-analytics.md` | Cơ sở dữ liệu phân tích dạng cột DuckDB OLAP in-memory, đọc trực tiếp Parquet siêu tốc |
| `references/object-storage-s3-minio.md` | Lưu trữ đối tượng phân tán MinIO tương thích AWS S3, đường dẫn tải an toàn Presigned URLs |
