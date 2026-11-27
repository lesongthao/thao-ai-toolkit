---
name: super-backend-api
description: "Thiết kế và xây dựng Backend API & Cơ sở dữ liệu theo hợp đồng: FastAPI Clean Architecture, Pydantic v2, JWT/RBAC, WebSocket, gRPC, Nginx SSL, OWASP Top 10, PostgreSQL, SQLite WAL, pgvector HNSW, ChromaDB, DuckDB, Redis/Kafka và S3/MinIO."
---

# Kiến Trúc Backend API & Dữ Liệu (`super-backend-api`)

1. **Hợp đồng chặt trước khi viết mã:** Chốt schema yêu cầu/phản hồi bằng Pydantic v2, mã trạng thái HTTP chuẩn và tách biệt *Authentication (Xác thực danh tính)* với *Authorization (Phân quyền truy cập)* tại máy chủ.
2. **Quản trị cấu hình & Bí mật:** Nạp biến môi trường qua `pydantic-settings` (`BaseSettings`), có `.env.example` đồng bộ; không hardcode khóa bí mật hay tin trường quyền hạn do client tự truyền.
3. **Bất đồng bộ sạch & Tách lõi nghiệp vụ:** Viết tầng dịch vụ thuần dữ liệu để kiểm thử đơn vị không cần bật máy chủ mạng; đẩy tác vụ nặng (suy luận AI/YOLO, giải mã video, đồng bộ lô lớn) sang worker/threadpool để không làm nghẽn vòng lặp `asyncio`.
4. **Kỷ luật SQLite WAL trên Windows & Đồng bộ lũy đẳng:** Với ứng dụng cục bộ hoặc biên, bật `PRAGMA journal_mode=WAL`, `busy_timeout >= 3000`, luôn đóng kết nối bằng `contextlib.closing()` để tránh lỗi khóa tệp `[WinError 32]`, và dùng khóa tự nhiên/con trỏ tăng dần (*Incremental Cursor*) khi đồng bộ dữ liệu ngoài.

## Tham khảo theo nhu cầu

- **Hợp đồng API & Triển khai chuẩn:** [Ghi chú triển khai API Contract](references/api-contract.md), [FastAPI Enterprise Architecture](references/fastapi-enterprise-architecture.md), [Pydantic v2 Validation](references/pydantic-v2-validation-and-schemas.md).
- **Bảo mật & Thời gian thực:** [JWT Auth & RBAC](references/jwt-auth-and-rbac-security.md), [OWASP Top 10 API Security](references/owasp-top-10-api-security.md), [Secrets Vault](references/secrets-management-vault.md), [WebSocket Realtime](references/websocket-realtime-streaming.md), [gRPC & Protobuf](references/grpc-protobuf-microservices.md), [Nginx SSL/TLS](references/nginx-reverse-proxy-ssl.md).
- **Dữ liệu, Vector & Hàng đợi:** [SQLite WAL Concurrency](references/sqlite-wal-concurrency-embedded.md), [PostgreSQL & Redis BullMQ](references/postgresql-prisma-bullmq.md), [pgvector HNSW](references/pgvector-hnsw-deepdive-and-tuning.md), [ChromaDB Tuning](references/chromadb-vector-store-tuning.md), [DuckDB OLAP](references/duckdb-inmemory-olap-analytics.md), [S3 & MinIO](references/object-storage-s3-minio.md), [Kafka & Flink](references/distributed-streaming-kafka-flink.md), [Airflow DAGs](references/data-engineering-airflow-dags.md).
