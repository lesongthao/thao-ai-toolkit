---
name: super-database-data
description: "Thiết kế dữ liệu, tối ưu truy vấn & migration: PostgreSQL, pgvector HNSW, ChromaDB, SQLite WAL nhúng, DuckDB OLAP, hàng đợi Redis BullMQ, luồng Kafka/Flink, Airflow và lưu trữ S3/MinIO."
---
# super-database-data

- Chọn database theo môi trường, không tự thêm cụm dịch vụ.
- CONCURRENTLY chỉ dùng với câu lệnh hỗ trợ; lập kế hoạch khóa, timeout, phục hồi.
- Kiểm quyền và dữ liệu cũ; đo truy vấn trước tối ưu.

## Tham khảo theo nhu cầu

- [Quản Trị ChromaDB Cấp Sản Xuất & Tinh Chỉnh Chỉ Mục HNSW](references/chromadb-vector-store-tuning.md)
- [Cẩm Nang Lập Lịch Luồng Dữ Liệu Lớn Apache Airflow](references/data-engineering-airflow-dags.md)
- [Cẩm Nang Xử Lý Dòng Dữ Liệu Phân Tán (Kafka & Flink)](references/distributed-streaming-kafka-flink.md)
- [Cẩm Nang Phân Tích Dữ Liệu Bảng Siêu Tốc Bằng DuckDB](references/duckdb-inmemory-olap-analytics.md)
- [Cẩm Nang Lưu Trữ Đối Tượng Bền Vững (S3 & MinIO)](references/object-storage-s3-minio.md)
- [Cẩm Nang Tối Ưu Chỉ Mục Đồ Thị pgvector HNSW](references/pgvector-hnsw-deepdive-and-tuning.md)
- [Quản Trị Cơ Sở Dữ Liệu PostgreSQL & Hàng Đợi Redis BullMQ](references/postgresql-prisma-bullmq.md)
- [Cấu Hình SQLite Tốc Độ Cao Với Chế Độ WAL (Write-Ahead Logging)](references/sqlite-wal-concurrency-embedded.md)
