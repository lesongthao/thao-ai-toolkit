# Cẩm Nang Chuẩn Truyền Thông Công Nghiệp OPC UA

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Kiến trúc thống nhất OPC (Open Platform Communications Unified Architecture - OPC UA):** Chuẩn truyền thông độc lập nền tảng dành cho nền công nghiệp 4.0 và tự động hóa nhà máy.
- **Ẩn dụ đời sống:** Giống như một hiệp ước ngôn ngữ toàn cầu trong khu công nghiệp: dù robot của Đức (KUKA), PLC của Nhật (Omron/Mitsubishi) hay biến tần của Mỹ (Rockwell), tất cả đều có thể trao đổi thông tin với nhau qua một giao thức chuẩn hóa duy nhất.
- **Mô hình không gian địa chỉ (Information Modeling):** Dữ liệu không chỉ là các con số vô hồn mà được tổ chức thành các đối tượng có thuộc tính, phương thức và mối quan hệ rõ ràng.

## 2. Các Tầng Kiến Trúc An Toàn Của OPC UA
1. **Tầng truyền dẫn (Transport):** Sử dụng giao thức nhị phân tối ưu hóa TCP (`opc.tcp://`) hoặc WebSockets.
2. **Tầng bảo mật (Security Layer):** Xác thực định danh hai chiều bằng chứng chỉ số X.509, mã hóa dữ liệu đường truyền bằng thuật toán AES-256.
3. **Mô hình Xuất bản / Đăng ký (PubSub):** Cho phép truyền dữ liệu thời gian thực tiền định (Deterministic) qua mạng công nghiệp TSN (Time-Sensitive Networking).

## 3. Mẫu Code Máy Khách OPC UA Bằng Python (asyncua)
```python
import asyncio
from asyncua import Client

async def read_factory_plc_telemetry(server_url: str) -> dict[str, float]:
    """
    Kết nối an toàn tới máy chủ OPC UA của dây chuyền lắp ráp và đọc thông số.
    
    Args:
        server_url: Địa chỉ kết nối máy chủ (ví dụ: 'opc.tcp://192.168.1.50:4840').
    Returns:
        Từ điển chứa giá trị áp suất khí nén và nhiệt độ dầu bôi trơn.
    """
    async with Client(url=server_url) as client:
        temp_node = client.get_node("ns=2;s=Line1.Robotics.OilTemperature")
        pressure_node = client.get_node("ns=2;s=Line1.Pneumatics.PressureBar")
        
        temp_val = await temp_node.read_value()
        pressure_val = await pressure_node.read_value()
        
        return {
            "oil_temperature_c": float(temp_val),
            "pneumatic_pressure_bar": float(pressure_val)
        }
```

## 4. Tiêu Chuẩn Thực Thi An Ninh Mạng Công Nghiệp
- Tuyệt đối không bật chế độ bảo mật `None` (không mã hóa) trên môi trường sản xuất thực tế.
- Luôn kiểm tra danh sách thu hồi chứng chỉ (CRL - Certificate Revocation List) để loại bỏ các cảm biến bị giả mạo.
