# Kiến Trúc Dự Án FastAPI Chuẩn Sản Xuất (Clean Architecture)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [tiangolo/fastapi](https://github.com/tiangolo/fastapi) · [pydantic/pydantic](https://github.com/pydantic/pydantic)  
> Mục tiêu: Xây dựng hệ thống Backend ổn định, dễ bảo trì và chịu tải cao

## 1. Cấu Trúc Thư Mục Chuẩn 3 Tầng
```text
app/
├── api/
│   ├── v1/
│   │   ├── endpoints/
│   │   │   ├── auth.py          # Đăng nhập, cấp token JWT
│   │   │   └── users.py         # Quản lý tài khoản
│   │   └── router.py            # Gộp tất cả endpoints v1
├── core/
│   ├── config.py                # Pydantic BaseSettings đọc từ .env
│   ├── security.py              # Mã hóa mật khẩu, verify JWT
│   └── exceptions.py            # Quản lý mã lỗi chung
├── models/                      # Bảng cơ sở dữ liệu (SQLAlchemy/SQLModel)
├── schemas/                     # Pydantic v2 schemas đầu vào & đầu ra
├── services/                    # Logic nghiệp vụ độc lập
└── main.py                      # Khởi tạo FastAPI app và middleware CORS
```

## 2. Mẫu Schema Pydantic v2 Có Kiểm Thực Chặt Chẽ
```python
"""Mẫu định nghĩa schema bằng Pydantic v2 có validate tiếng Việt."""
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreateRequest(BaseModel):
    """Schema dữ liệu khi đăng ký tài khoản mới."""
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr = Field(description="Email đăng nhập của người dùng")
    full_name: str = Field(min_length=2, max_length=100, description="Họ và tên đầy đủ")
    password: str = Field(min_length=8, description="Mật khẩu tối thiểu 8 ký tự")


class UserResponse(BaseModel):
    """Schema dữ liệu an toàn trả về cho client (không chứa password)."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    is_active: bool
```

## 3. Checklist Bảo Mật API Trước Khi Release
- [x] Đã cấu hình CORS chỉ cho phép các domain được chỉ định (không dùng `allow_origins=["*"]` trên production).
- [x] Đã bật rate limiting để ngăn chặn tấn công từ chối dịch vụ (DDoS / Brute-force).
- [x] Đã loại bỏ mật khẩu thô và secret keys khỏi toàn bộ file log.
