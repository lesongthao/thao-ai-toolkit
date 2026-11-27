# Cẩm Nang Bảo Mật Phần Cứng & Khởi Động An Toàn (Secure Boot)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Khởi động an toàn (Secure Boot):** Chuỗi tin cậy phần cứng (Root of Trust) đảm bảo chỉ có firmware đã được ký số bằng khóa bí mật của nhà sản xuất mới được phép chạy trên vi điều khiển.
- **ARM TrustZone-M:** Phân chia chip vi điều khiển thành hai thế giới vật lý riêng biệt: Thế giới an toàn (Secure World - nơi giữ khóa mật mã và bộ giải mã) và Thế giới thông thường (Non-Secure World - nơi chạy ứng dụng người dùng và kết nối mạng).
- **Hàm chống sao chép vật lý (Physically Unclonable Function - PUF):** Tận dụng sự sai khác siêu vi mô không thể lặp lại trong quá trình sản xuất silicon của chip để sinh ra "vân tay sinh học" duy nhất cho mỗi con chip làm khóa mã hóa gốc.

## 2. Chuỗi Tin Cậy Khởi Động An Toàn (Chain of Trust)
```text
[Mã Boot ROM ghi cứng trong chip silicon (Root of Trust)]
                          │ (Xác minh chữ ký số RSA/ECDSA)
                          ▼
            [Bộ nạp khởi động cấp 1 (BL1)]
                          │ (Kiểm tra tính toàn vẹn SHA-256)
                          ▼
            [Bộ nạp khởi động cấp 2 (BL2)]
                          │
                          ▼
        [Firmware ứng dụng người dùng đã ký số]
```

## 3. Khung Cấu Hình Ký Số Firmware Bằng Python
```python
import hashlib
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

def sign_firmware_binary(binary_data: bytes, private_key: ec.EllipticCurvePrivateKey) -> bytes:
    """
    Ký số tệp nhị phân firmware bằng thuật toán đường cong Elliptic ECDSA.
    
    Args:
        binary_data: Nội dung nhị phân của tệp firmware.
        private_key: Khóa bí mật của nhà sản xuất (lưu trong HSM).
    Returns:
        Chữ ký số mật mã đính kèm ở chân tệp firmware.
    """
    # Tính mã băm SHA-256 của firmware
    firmware_hash = hashlib.sha256(binary_data).digest()
    
    # Thực hiện ký số bằng ECDSA SECP256R1
    signature = private_key.sign(
        firmware_hash,
        ec.ECDSA(hashes.SHA256())
    )
    return binary_data + signature
```

## 4. Tiêu Chuẩn Phòng Chống Tấn Công Vật Lý
- Kích hoạt cơ chế chống can thiệp vật lý (Tamper Detection) để tự động xóa sạch khóa mật mã trong RAM khi phát hiện khoan phá vỏ chip hoặc sụt áp đột ngột (Glitch Attack).
- Luôn bật mã hóa bộ nhớ ngoài (Flash Encryption) với chuẩn mã hóa AES-XTS.
