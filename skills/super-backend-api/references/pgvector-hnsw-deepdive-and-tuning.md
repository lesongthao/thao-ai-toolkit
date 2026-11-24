# Cẩm Nang Tối Ưu Chỉ Mục Đồ Thị pgvector HNSW

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **pgvector HNSW (Hierarchical Navigable Small World):** Chỉ mục đồ thị đa tầng tốc độ cao tích hợp trực tiếp vào PostgreSQL, cho phép tìm kiếm hàng triệu véc-tơ ngữ nghĩa trong tích tắc.
- **Ẩn dụ đời sống:** Giống như mạng lưới giao thông liên tỉnh: tầng trên cùng là các tuyến cao tốc Bắc - Nam nhảy cóc qua các thành phố lớn (nhảy bước lớn); khi tới gần đích, bạn rẽ xuống đường quốc lộ, rồi xuống ngõ nhỏ để tìm chính xác số nhà cần đến.
- **Vượt trội so với IVFFlat:** HNSW không cần phải chạy lại lệnh huấn luyện (Train) khi dữ liệu tăng dần và mang lại độ chính xác (Recall > 98%) cao hơn vượt bậc so với chỉ mục phân cụm IVFFlat.

## 2. Hai Tham Số Tối Ưu Vàng Của Chỉ Mục HNSW
1. **Hệ số kết nối (`m`):** Số lượng liên kết tối đa giữa mỗi nút đồ thị với các nút lân cận (thường chọn từ 16 đến 64). Giá trị `m` càng lớn thì đồ thị càng chặt chẽ nhưng tốn nhiều dung lượng RAM hơn.
2. **Kích thước hàng đợi xây dựng (`ef_construction`):** Độ sâu tìm kiếm khi tạo chỉ mục (thường chọn từ 64 đến 256). Giá trị càng cao thì thời gian lập chỉ mục lâu hơn nhưng chất lượng tìm kiếm lúc truy vấn sẽ cực nhanh và chính xác.

## 3. Câu Lệnh SQL Khởi Tạo Chỉ Mục HNSW Chuẩn Sản Xuất
```sql
-- Cài đặt tiện ích mở rộng pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- Tạo bảng lưu trữ nhúng véc-tơ tài liệu kỹ thuật
CREATE TABLE IF NOT EXISTS technical_embeddings (
    id BIGSERIAL PRIMARY KEY,
    document_title TEXT NOT NULL,
    chunk_content TEXT NOT NULL,
    embedding vector(1536) -- Chiều véc-tơ chuẩn của OpenAI text-embedding-3-small
);

-- Khởi tạo chỉ mục đồ thị HNSW với độ chính xác cao
CREATE INDEX IF NOT EXISTS idx_technical_embeddings_hnsw 
ON technical_embeddings 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 24, ef_construction = 128);

-- Tối ưu tham số hàng đợi khi truy vấn tìm kiếm
SET hnsw.ef_search = 64;
```

## 4. Tiêu Chuẩn Cấu Hình Bộ Nhớ PostgreSQL
- Đảm bảo tham số cấu hình `maintenance_work_mem` đủ lớn (tối thiểu 1GB - 2GB) trong quá trình tạo chỉ mục HNSW để toàn bộ đồ thị được dựng trực tiếp trong RAM.
- Luôn kết hợp phân vùng bảng (Table Partitioning) theo tháng hoặc theo dự án khi kích thước dữ liệu vượt quá 10 triệu bản ghi.
