# Xác Thực Dữ Liệu Chặt Chẽ Với Pydantic v2 Trong FastAPI

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Xây dựng các lớp dữ liệu *(Data Models)* chuẩn mực, tự động kiểm tra định dạng dữ liệu đầu vào API, ngăn chặn mã độc chèn ép *(Injection)* và ép kiểu an toàn với Pydantic v2.

---

## 1. Bản Chất Pydantic v2 Trong FastAPI (Theo Feynman)

- **Tại sao không dùng `dict` thông thường?** Nếu dùng từ điển dictionary tự do, người dùng có thể gửi tuổi là một chuỗi chữ `"hai mươi"` hoặc gửi biển số xe là `None` $\rightarrow$ Chương trình Python sẽ bị sập bất ngờ với lỗi `TypeError` hoặc `KeyError`!
- **Pydantic v2:** Giống như một **nhân viên hải quan tại cửa khẩu sân bay**:
  - Soi từng trường thông tin trên hộ chiếu (tên, ngày sinh, số căn cước).
  - Nếu sai định dạng $\rightarrow$ Chặn ngay tại cửa khẩu và phát ra thông báo lỗi chi tiết, không cho phép dữ liệu bẩn lọt vào tầng xử lý logic bên trong!

---

## 2. Mã Mẫu: Schema Quản Lý Phương Tiện Vào Ra Bãi Xe

```python
"""Module định nghĩa lược đồ dữ liệu Pydantic v2 cho hệ thống quản lý xe."""

import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class VehicleCheckInRequest(BaseModel):
    """Khuôn mẫu dữ liệu gửi lên khi xe tiến vào cổng bãi đỗ."""

    plate_number: str = Field(
        ...,
        min_length=7,
        max_length=12,
        description="Biển số xe chuẩn hóa (Ví dụ: 30G-123.45)",
    )
    vehicle_type: str = Field(
        default="CAR",
        description="Loại xe: CAR, MOTORCYCLE, BUS, TRUCK",
    )
    camera_id: str = Field(
        ...,
        description="Mã định danh camera cổng vào (Ví dụ: CAM_ENTRY_01)",
    )
    captured_at: Optional[datetime] = Field(
        default_factory=datetime.utcnow,
        description="Dấu thời gian chụp ảnh UTC",
    )

    @field_validator("plate_number")
    @classmethod
    def validate_vietnamese_plate(cls, v: str) -> str:
        """Kiểm tra và chuẩn hóa ký tự biển số xe Việt Nam."""
        cleaned = re.sub(r"[\s.-]", "", v).upper()
        if not re.match(r"^[0-9]{2}[A-Z]{1,2}[0-9]{4,5}$", cleaned):
            raise ValueError(
                f"Biển số xe '{v}' không đúng định dạng quy chuẩn của Cục Đăng kiểm Việt Nam!"
            )
        return cleaned


class VehicleCheckInResponse(BaseModel):
    """Dữ liệu trả về cho cổng barrier."""

    ticket_id: str
    plate_number: str
    barrier_action: str = Field(description="Lệnh điều khiển: OPEN hoặc REJECT")
    message: str
```

---

## 3. Điểm Mới Của Pydantic v2 So Với v1
- Viết bằng nhân Rust bên dưới $\rightarrow$ Tốc độ kiểm tra dữ liệu nhanh hơn gấp 5 đến 17 lần so với Pydantic v1.
- Dùng cú pháp `@field_validator` thay cho `@validator` cũ.
