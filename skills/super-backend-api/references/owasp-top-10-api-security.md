# Cẩm Nang An Ninh Ứng Dụng & Phòng Vệ OWASP Top 10

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Dự án an ninh ứng dụng web mở (OWASP - Open Web Application Security Project):** Bảng tổng hợp 10 lỗ hổng an ninh nguy hiểm nhất thế giới mà mọi kỹ sư phần mềm bắt buộc phải phòng tránh.
- **Ẩn dụ đời sống:** Giống như 10 điều cấm kỵ khi xây nhà: không để cửa sổ mở toang, không giấu chìa khóa dưới thảm chùi chân, và không cho người lạ bước thẳng vào phòng ngủ mà không hỏi giấy tờ.
- **Cơ chế giới hạn tần suất (Rate Limiting):** Chặn các cuộc tấn công từ chối dịch vụ (DDoS) hoặc vét cạn mật khẩu bằng cách giới hạn mỗi địa chỉ IP chỉ được gửi tối đa một số lượng yêu cầu trong 1 phút.

## 2. Ma Trận Phòng Vệ Các Lỗ Hổng Phổ Biến Nhất
| Mã lỗ hổng | Tên tấn công nguy hiểm | Giải pháp kỹ thuật bắt buộc |
| :--- | :--- | :--- |
| **API1: BOLA** | Truy cập trái phép đối tượng khác | Kiểm tra quyền sở hữu ID (`user_id == token.user_id`) ở tầng database |
| **API2: Broken Auth** | Bẻ khóa phiên đăng nhập | Dùng JWT mã hóa SHA-256 có thời hạn ngắn (15 phút), lưu Refresh Token an toàn |
| **API4: Resource Exhaustion** | Tấn công cạn kiệt tài nguyên | Bật Rate Limiting (100 req/min) qua Redis Token Bucket |
| **API8: Security Misconfig** | Lộ thông tin lỗi debug | Tắt cờ `debug=True` trên production, ẩn stacktrace khỏi client |

## 3. Khung Triển Khai Rate Limiting Trong FastAPI (SlowAPI)
```python
from fastapi import FastAPI, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Khởi tạo bộ giới hạn dựa trên địa chỉ IP client
limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/v1/auth/login")
@limiter.limit("5/minute") # Tối đa 5 lần thử đăng nhập mỗi phút
async def login_endpoint(request: Request):
    """Điểm cuối đăng nhập an toàn chống tấn công Brute-force."""
    return {"message": "Đang xử lý đăng nhập an toàn..."}
```

## 4. Tiêu Chuẩn Kiểm Soát An Ninh
- Luôn lọc sạch và xác thực dữ liệu đầu vào bằng thư viện Pydantic để triệt tiêu hoàn toàn tấn công chèn lệnh (SQL Injection).
- Cấu hình tiêu đề bảo mật HTTP (Security Headers: `X-Content-Type-Options: nosniff`, `Content-Security-Policy`).\n