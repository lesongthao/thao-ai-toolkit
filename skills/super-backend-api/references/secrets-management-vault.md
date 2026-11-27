# Cẩm Nang Quản Lý Khóa Bí Mật & Mã Hóa HashiCorp Vault

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Quản lý thông tin mật (Secrets Management):** Giải pháp tập trung hóa việc lưu trữ, kiểm soát truy cập và luân chuyển (Rotation) các API Keys, mật khẩu cơ sở dữ liệu và chứng chỉ mã hóa.
- **Ẩn dụ đời sống:** Giống như két sắt thông minh trong ngân hàng: thay vì mỗi nhân viên cầm một chiếc chìa khóa riêng (dễ bị rơi mất hoặc sao chép trộm), toàn bộ chìa khóa được cất vào két sắt trung tâm; mỗi khi cần dùng, két sắt chỉ cấp một chiếc thẻ tạm thời tự hủy sau 1 giờ.
- **Nguyên tắc "Zero Hardcoded Secrets":** Không bao giờ được phép xuất hiện dù chỉ một ký tự mật khẩu hay token trong mã nguồn, tệp cấu hình hay lịch sử Git.

## 2. Kiến Trúc Cấp Phát Thông Tin Mật Động (Dynamic Secrets)
```text
[Ứng dụng Backend / AI Agent]
              │
              │ 1. Xác thực định danh (K8s ServiceAccount / AppRole)
              ▼
   [Máy Chủ HashiCorp Vault]
              │
              │ 2. Tự động sinh tài khoản DB tạm thời có hạn dùng (TTL = 1h)
              ▼
    [Cơ Sở Dữ Liệu PostgreSQL]
```

## 3. Mẫu Đọc Thông Tin Mật Từ Vault Bằng Python (hvac)
```python
import hvac
import os

def retrieve_database_credentials() -> dict[str, str]:
    """
    Truy xuất thông tin đăng nhập database an toàn từ máy chủ HashiCorp Vault.
    """
    vault_url = os.getenv("VAULT_ADDR", "https://vault.internal.vn:8200")
    vault_token = os.getenv("VAULT_TOKEN") # Được cấp phát động từ container runtime
    
    client = hvac.Client(url=vault_url, token=vault_token)
    if not client.is_authenticated():
        raise PermissionError("Xác thực định danh với Vault thất bại!")
        
    secret_response = client.secrets.kv.v2.read_secret_version(
        path="production/database/postgres",
        mount_point="secret"
    )
    
    credentials = secret_response["data"]["data"]
    return {
        "username": credentials["username"],
        "password": credentials["password"]
    }
```

## 4. Tiêu Chuẩn Thực Hành Bảo Mật
- Thiết lập cơ chế tự động xoay vòng khóa (Automated Secret Rotation) mỗi 30 ngày.
- Bật cơ chế kiểm toán vết truy cập (Audit Logging) để biết chính xác ai đã đọc mật khẩu vào lúc nào.\n
