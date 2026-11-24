---
name: super-backend-api
description: "Thiết kế và xây dựng Backend API & Cơ sở dữ liệu theo hợp đồng: FastAPI Clean Architecture, Pydantic v2, JWT/RBAC, WebSocket, gRPC, Nginx SSL, OWASP Top 10, PostgreSQL, SQLite WAL, pgvector HNSW, ChromaDB, DuckDB, Redis/Kafka và S3/MinIO."
---

# Kiến Trúc Backend API & Dữ Liệu (`super-backend-api`)

1. Ghi rõ hợp đồng request/response, trạng thái lỗi và phân tách *Authentication (Xác thực danh tính)* với *Authorization (Phân quyền truy cập)* ở phía máy chủ trước khi code endpoint.
2. Nạp bí mật từ `.env` qua `pydantic-settings` (`BaseSettings`), không hardcode token hay tin `role` do client gửi.
3. Tách xử lý nghiệp vụ thuần để kiểm thử độc lập; không để tác vụ I/O hoặc video/AI nặng chặn vòng lặp `async`.
4. Chọn database vừa tầm bài toán (ưu tiên SQLite WAL cho ứng dụng cục bộ, PostgreSQL/pgvector khi cần đồng thời lớn); đo truy vấn trước khi tối ưu chỉ mục.

## Tham khảo theo nhu cầu

- **Hợp đồng API & Triển khai chuẩn:** [Ghi chú triển khai API Contract](references/api-contract.md), [FastAPI Enterprise Architecture](references/fastapi-enterprise-architecture.md), [Pydantic v2 Validation](references/pydantic-v2-validation-and-schemas.md).
- **Bảo mật & Thời gian thực:** [JWT Auth & RBAC](references/jwt-auth-and-rbac-security.md), [OWASP Top 10 API Security](references/owasp-top-10-api-security.md), [Secrets Vault](references/secrets-management-vault.md), [WebSocket Realtime](references/websocket-realtime-streaming.md), [gRPC & Protobuf](references/grpc-protobuf-microservices.md), [Nginx SSL/TLS](references/nginx-reverse-proxy-ssl.md).
- **Dữ liệu, Vector & Hàng đợi:** [SQLite WAL Concurrency](references/sqlite-wal-concurrency-embedded.md), [PostgreSQL & Redis BullMQ](references/postgresql-prisma-bullmq.md), [pgvector HNSW](references/pgvector-hnsw-deepdive-and-tuning.md), [ChromaDB Tuning](references/chromadb-vector-store-tuning.md), [DuckDB OLAP](references/duckdb-inmemory-olap-analytics.md), [S3 & MinIO](references/object-storage-s3-minio.md), [Kafka & Flink](references/distributed-streaming-kafka-flink.md), [Airflow DAGs](references/data-engineering-airflow-dags.md).
