# Cẩm Nang Lưu Trữ Đối Tượng Bền Vững (S3 & MinIO)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Lưu trữ đối tượng (Object Storage):** Hệ thống lưu trữ các tệp phi cấu trúc có dung lượng khổng lồ (ảnh camera chất lượng cao, video ghi hình 24/7, checkpoint mô hình Deep Learning hàng chục GB) theo dạng cặp khóa - giá trị phân tán.
- **MinIO:** Máy chủ lưu trữ đối tượng mã nguồn mở hiệu năng cao tương thích 100% với chuẩn giao diện AWS S3 API, cho phép tự dựng cụm lưu trữ riêng trong nhà máy hoặc bãi đỗ xe nội bộ.
- **Đường dẫn có chữ ký giới hạn thời gian (Presigned URLs):** Tạo ra một đường link an toàn chỉ có hiệu lực trong 5 phút cho phép ứng dụng tải trực tiếp video lên máy chủ lưu trữ mà không cần đi vòng qua Backend API làm nghẽn mạng.

## 2. Luồng Tải Ảnh Trực Tiếp Giảm Tải Cho Máy Chủ Backend
```text
[Camera AI / Thiết Bị Biên]
           │
           │ 1. Xin đường dẫn an toàn (Get Presigned Upload URL)
           ▼
    [Backend FastAPI]
           │
           │ 2. Cấp Presigned URL có chữ ký mật mã (Hiệu lực 5 phút)
           ▼
[Camera AI] ── 3. Tải trực tiếp video 4K lên ──> [Cụm MinIO / S3 Storage]
```

## 3. Mẫu Tạo Presigned URL Bằng Python Boto3
```python
import boto3
from botocore.client import Config

def generate_presigned_upload_url(bucket_name: str, object_name: str, expires_in: int = 300) -> str:
    """
    Sinh đường dẫn tải lên trực tiếp MinIO/S3 an toàn cho camera trạm biên.
    """
    s3_client = boto3.client(
        's3',
        endpoint_url='http://minio.internal.vn:9000',
        aws_access_key_id='thao_minio_admin',
        aws_secret_access_key='SecretMinioKey2026',
        config=Config(signature_version='s3v4')
    )
    
    presigned_url = s3_client.generate_presigned_url(
        'put_object',
        Params={'Bucket': bucket_name, 'Key': object_name},
        ExpiresIn=expires_in
    )
    return presigned_url
```

## 4. Tiêu Chuẩn An Toàn Dữ Liệu
- Thiết lập vòng đời tệp (Lifecycle Rules) để tự động xóa hoặc chuyển video camera cũ quá 30 ngày sang ổ cứng lưu trữ lạnh (Cold Storage) để tiết kiệm chi phí.
- Bật cơ chế phiên bản hóa (Bucket Versioning) để phòng chống việc vô tình ghi đè hoặc bị mã độc xóa mất trọng số mô hình AI.\n
