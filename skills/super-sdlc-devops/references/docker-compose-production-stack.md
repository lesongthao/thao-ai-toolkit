# Cẩm Nang Điều Phối Cụm Dịch Vụ Docker Compose

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Điều phối cụm dịch vụ (Docker Compose):** Công cụ định nghĩa và vận hành nhiều container liên kết với nhau chỉ bằng một tệp cấu hình YAML duy nhất.
- **Ẩn dụ đời sống:** Giống như dàn nhạc giao hưởng: thay vì người kỹ sư phải chạy từng lệnh khởi động trống, đàn vĩ cầm, kèn đồng riêng rẽ, Docker Compose là người nhạc trưởng gõ đũa một cái là toàn bộ hệ thống (Web API, Cơ sở dữ liệu, Hàng đợi, Vector DB) cùng hòa âm nhịp nhàng.
- **Kiểm tra sức khỏe sống còn (Healthcheck):** Cơ chế định kỳ gửi tín hiệu kiểm tra xem dịch vụ có thực sự sẵn sàng nhận tải hay không trước khi cho phép dịch vụ khác kết nối tới.

## 2. Cấu Hình Cụm AI & Dữ Liệu Hoàn Chỉnh (docker-compose.yml)
```yaml
version: '3.8'

services:
  # Dịch vụ Backend FastAPI
  backend-api:
    build:
      context: .
      dockerfile: Dockerfile
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL:?Set DATABASE_URL}
      - REDIS_URL=redis://redis-cache:6379/0
    depends_on:
      postgres-db:
        condition: service_healthy
    networks:
      - internal-net

  # Cơ sở dữ liệu PostgreSQL 16 tích hợp pgvector
  postgres-db:
    image: pgvector/pgvector:pg16
    restart: unless-stopped
    environment:
      POSTGRES_USER: thao_admin
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Set POSTGRES_PASSWORD}
      POSTGRES_DB: thao_toolkit_db
    volumes:
      - pgdata_volume:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U thao_admin -d thao_toolkit_db"]
      interval: 5s
      timeout: 5s
      retries: 5
    networks:
      - internal-net

networks:
  internal-net:
    driver: bridge

volumes:
  pgdata_volume:
    driver: local
```

## 3. Tiêu Chuẩn Quản Trị Hệ Thống
- Sử dụng mạng nội bộ ảo cách ly (`bridge`) để các dịch vụ giao tiếp với nhau mà không cần công khai cổng ra Internet ngoài.
- Dữ liệu cơ sở dữ liệu bắt buộc phải gắn kết vào ổ đĩa bền vững (Named Volumes) để dữ liệu không bị biến mất khi khởi động lại container.\n