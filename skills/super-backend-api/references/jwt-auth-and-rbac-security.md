# Xác Thực JWT & Phân Quyền Vai Trò (RBAC) Trong FastAPI

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Bảo vệ hệ thống API bằng mã thông báo JSON Web Token (JWT), phân quyền chi tiết theo vai trò *(RBAC - Role-Based Access Control)*: Người quản trị (Admin), Nhân viên trực ca (Operator), và Khách hàng (User).

---

## 1. Bản Chất JWT & Phân Quyền (Theo Feynman)

- **JWT (JSON Web Token):** Giống như một **chiếc vòng đeo tay vào cổng sự kiện âm nhạc**:
  - Ban tổ chức ký tên đóng dấu chìm lên vòng tay (bằng chữ ký số bí mật `SECRET_KEY`).
  - Trên vòng tay ghi rõ: *"Anh Thao - Quyền: Kỹ sư trưởng"*, *"Hạn dùng: Hết 24h hôm nay"*.
  - Mỗi khi anh Thao đi qua cửa phòng kỹ thuật, bảo vệ chỉ cần soi dấu chìm trên vòng tay mà không cần phải gọi điện hỏi lại giám đốc!
- **RBAC (Role-Based Access Control):**
  - Nhân viên trực ca *(Operator)*: Chỉ được bấm nút mở barrier và xem camera.
  - Quản trị viên *(Admin)*: Được quyền xóa lịch sử xe, sửa cấu hình giá vé và quản lý tài khoản.

---

## 2. Mã Mẫu FastAPI: Dependency Kiểm Tra Quyền Hạn (Role Guard)

```python
"""Module xác thực JWT và kiểm soát quyền truy cập theo vai trò (RBAC)."""

from typing import List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

security = HTTPBearer()
import os
SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"


def verify_current_user_role(required_roles: List[str]):
    """Tạo chốt chặn kiểm tra vai trò người dùng trước khi vào Endpoint."""

    def role_checker(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
        token = credentials.credentials
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_role = payload.get("role", "GUEST")

            if user_role not in required_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Từ chối truy cập: Tài khoản cần quyền {required_roles} nhưng bạn đang là {user_role}",
                )
            return payload

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Mã đăng nhập (Token) đã hết hạn, vui lòng đăng nhập lại!",
            )
        except jwt.PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Mã đăng nhập không hợp lệ hoặc bị giả mạo!",
            )

    return role_checker
```

---

## 3. Quy Tắc Bảo Mật An Toàn Tuyệt Đối
1. **Khóa bí mật:** `SECRET_KEY` bắt buộc đọc từ biến môi trường `.env`, tuyệt đối không commit lên GitHub.
2. **Thời hạn Token (Expiration):** Thiết lập `access_token` ngắn (15 - 60 phút) kết hợp `refresh_token` để giảm thiểu rủi ro nếu bị lộ mã token.
