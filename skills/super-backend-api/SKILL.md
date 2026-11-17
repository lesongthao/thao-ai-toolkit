---
name: super-backend-api
description: "Kiến trúc Backend nâng cao theo hợp đồng: FastAPI Clean Architecture, Pydantic v2, xác thực JWT/RBAC, WebSocket thời gian thực, gRPC/Protobuf, Nginx SSL, OWASP Top 10 và quản lý bí mật Vault."
---
# super-backend-api

- Endpoint thông thường ưu tiên thao-fastapi; chỉ dùng phần nâng cao khi cần.
- Giữ cấu trúc hiện có, chỉ tách tầng khi có lợi cho kiểm thử/bảo trì.

## Tham khảo theo nhu cầu

- [Kiến Trúc Dự Án FastAPI Chuẩn Sản Xuất (Clean Architecture)](references/fastapi-enterprise-architecture.md)
- [Cẩm Nang Giao Tiếp Vi Dịch Vụ Siêu Tốc gRPC & Protocol Buffers](references/grpc-protobuf-microservices.md)
- [Xác Thực JWT & Phân Quyền Vai Trò (RBAC) Trong FastAPI](references/jwt-auth-and-rbac-security.md)
- [Cẩm Nang Cổng Chuyển Tiếp Nginx & Chứng Chỉ SSL/TLS](references/nginx-reverse-proxy-ssl.md)
- [Cẩm Nang An Ninh Ứng Dụng & Phòng Vệ OWASP Top 10](references/owasp-top-10-api-security.md)
- [Xác Thực Dữ Liệu Chặt Chẽ Với Pydantic v2 Trong FastAPI](references/pydantic-v2-validation-and-schemas.md)
- [Cẩm Nang Quản Lý Khóa Bí Mật & Mã Hóa HashiCorp Vault](references/secrets-management-vault.md)
- [Kênh Truyền Hai Chiều Thời Gian Thực Bằng WebSocket Trong FastAPI](references/websocket-realtime-streaming.md)
