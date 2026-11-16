---
name: super-backend-api
description: Xây dựng hệ thống Backend chuyên nghiệp bằng FastAPI Python 3.12 và NestJS; Pydantic v2 schemas, OpenAPI 3.1, xác thực JWT/OAuth2, phân quyền RBAC và xử lý bất đồng bộ.
---

# Super Skill: Enterprise Backend API (Kiến Trúc Backend Cấp Doanh Nghiệp)

Bộ kỹ năng thiết kế, xây dựng và tối ưu hóa hệ thống Backend hiệu năng cao:
- Triển khai REST API chuẩn mực bằng FastAPI (Python 3.12) và NestJS (TypeScript).
- Kiểm thực dữ liệu nghiêm ngặt qua Pydantic v2 schemas, tự động sinh tài liệu OpenAPI 3.1.
- Bảo mật tầng API: Xác thực JWT/OAuth2, phân quyền theo vai trò (RBAC), giới hạn tần suất gọi (Rate Limiting).
- Xử lý tác vụ nền bất đồng bộ (Background Tasks & Async Workers).

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi cần tạo mới router, endpoint, hoặc cấu trúc dịch vụ backend.
- Khi cần viết schema dữ liệu Pydantic hoặc validate request đầu vào.
- Khi cần thiết lập phân quyền người dùng, bảo mật API token hoặc xử lý phân trang (Pagination).
- **Từ khóa kích hoạt:** *"viết api backend"*, *"fastapi router"*, *"pydantic schema"*, *"nestjs"*, *"xác thực jwt"*, *"phân quyền rbac"*, *"rate limit"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Type-Safety Tuyệt Đối:** 100% tham số request và response phải được định nghĩa bằng Type Hints và Pydantic Model; không trả về dict tự do thiếu kiểm soát.
2. **Xử Lý Lỗi Tập Trung:** Luôn sử dụng Custom Exception Handlers; trả về mã lỗi HTTP chuẩn (400, 401, 403, 404, 422, 500) kèm thông điệp tiếng Việt thân thiện.
3. **Phân Tách Trách Nhiệm (Clean Architecture):** Tách bạch rõ 3 tầng: `Routers` (nhận request) $\to$ `Services` (xử lý logic nghiệp vụ) $\to$ `Repositories` (truy vấn database).

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/fastapi-enterprise-architecture.md` | Cấu trúc thư mục dự án FastAPI chuẩn doanh nghiệp, Clean Architecture 3 tầng |
| `references/pydantic-v2-validation-and-schemas.md` | Xác thực dữ liệu đầu vào Pydantic v2 chuẩn xác, chuẩn hóa biển số xe Việt Nam |
| `references/jwt-auth-and-rbac-security.md` | Xác thực JWT Token và chốt chặn phân quyền theo vai trò (RBAC) Admin / Operator |
| `references/websocket-realtime-streaming.md` | Kênh WebSocket hai chiều thời gian thực, quản lý ConnectionManager broadcast không nghẽn |
| `references/nginx-reverse-proxy-ssl.md` | Cổng chuyển tiếp ngược Nginx, nén Gzip, cân bằng tải Load Balancing, chứng chỉ SSL Let's Encrypt |
| `references/grpc-protobuf-microservices.md` | Giao tiếp nhị phân siêu tốc gRPC & Protocol Buffers HTTP/2 cho Microservices bãi đỗ xe |
| `references/owasp-top-10-api-security.md` | Phòng vệ 10 lỗ hổng nguy hiểm nhất OWASP API, chống BOLA, Rate Limiting Token Bucket qua Redis |
| `references/secrets-management-vault.md` | Quản lý thông tin mật HashiCorp Vault, tự động cấp tài nguyên động Dynamic Secrets và xoay vòng khóa |
