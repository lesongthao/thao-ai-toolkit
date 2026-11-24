# Cẩm Nang Đóng Gói Docker Tối Ưu Đa Tầng (Multi-Stage Dockerfile)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Đóng gói Docker (Containerization):** Đóng gói toàn bộ ứng dụng, thư viện phụ thuộc và môi trường chạy vào một chiếc "thùng hàng tiêu chuẩn" (Container), đảm bảo chạy đồng nhất trên mọi máy chủ mà không sợ lỗi "trên máy tôi vẫn chạy bình thường".
- **Kỹ thuật xây dựng đa tầng (Multi-Stage Build):** Tách biệt quy trình xây dựng làm 2 giai đoạn:
  - *Tầng 1 (Build Stage):* Sử dụng môi trường nặng nề chứa trình biên dịch GCC, Python SDK, công cụ build để tải và đóng gói bánh xe thư viện (Wheels).
  - *Tầng 2 (Runtime Stage):* Chỉ sao chép các tệp thực thi sạch sang một image hệ điều hành tối giản (ví dụ `python:3.12-slim`), cắt giảm kích thước image từ 2.5 GB xuống dưới 90 MB.
- **Ẩn dụ đời sống:** Giống như một công trường xây dựng: sau khi tòa nhà hoàn thành, ta dọn sạch giàn giáo, máy trộn bê tông và xà bần, chỉ bàn giao lại ngôi nhà sạch đẹp cho gia chủ dọn vào ở.

## 2. Quy Chuẩn Dockerfile Cho Ứng Dụng AI / FastAPI (Python 3.12)
```dockerfile
# GIAI ĐOẠN 1: Xây dựng và biên dịch thư viện (Builder)
FROM python:3.12-slim AS builder

WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# GIAI ĐOẠN 2: Môi trường chạy sản xuất siêu nhẹ (Final Runtime)
FROM python:3.12-slim AS final

# Tạo người dùng không đặc quyền (Non-root User) để phòng vệ an ninh mạng
RUN useradd -u 10001 -m appuser
WORKDIR /app

# Sao chép các gói thư viện đã build từ giai đoạn 1
COPY --from=builder /root/.local /home/appuser/.local
COPY --chown=appuser:appuser . /app

ENV PATH=/home/appuser/.local/bin:$PATH
USER appuser

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 3. Tiêu Chuẩn An Toàn Vận Hành Container
- Luôn sử dụng tệp `.dockerignore` để loại bỏ các tệp nhạy cảm (`.env`, `.git`, `__pycache__`, dữ liệu mô hình thô).
- Tuyệt đối không chạy container dưới quyền người dùng gốc `root` trên môi trường sản xuất thực tế.\n