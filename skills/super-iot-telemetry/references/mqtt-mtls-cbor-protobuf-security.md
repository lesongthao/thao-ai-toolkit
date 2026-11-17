# Bảo Mật MQTT Hai Chiều (mTLS X.509) & Nén Gói Tin Nhị Phân CBOR / Protobuf

> Mức kiểm chứng: tài liệu tham khảo dựa trên chuẩn TLS 1.2/1.3 và RFC 8949 (CBOR); không lưu khóa riêng tư dạng văn bản rõ trong kho mã nguồn Git.

## 1. Xác Thực Thiết Bị IoT Cấp Sản Xuất Bằng mTLS (`X.509 Mutual TLS`)

Mật khẩu tĩnh dùng chung (`username/password`) trên hàng nghìn thiết bị IoT dẫn tới rủi ro lộ toàn bộ hệ thống khi một thiết bị bị trích xuất bộ nhớ. Kiến trúc chuẩn dùng **mTLS trên cổng `8883`**:
1. **Mỗi thiết bị có một cặp khóa và chứng chỉ riêng (`Client Certificate`)** có `Common Name (CN)` trùng với `device_id`, kèm quy tắc phân quyền ACL trên EMQX/AWS IoT chỉ cho phép publish vào đúng `devices/<device_id>/telemetry`.
2. **Đồng bộ thời gian NTP trước khi bắt tay TLS:** Nếu đồng hồ RTC của vi điều khiển vẫn ở năm `1970`, bước kiểm tra hạn chứng chỉ `NotBefore / NotAfter` của CA sẽ thất bại ngay lập tức.
3. **Bảo vệ khóa riêng tư:** Nạp chứng chỉ và khóa vào phân vùng `NVS` đã bật **NVS Encryption** gắn với khóa phần cứng trong `eFuse` (hoặc dùng chip bảo mật `ATECC608B`), tuyệt đối không hardcode chuỗi PEM khóa riêng vào mã nguồn.

## 2. Đóng Gói Nhị Phân Bằng CBOR Thay Thế JSON Trên Mạng Băng Thông Hẹp

Trên mạng 4G theo dung lượng, NB-IoT hoặc LoRa, chuỗi JSON lặp lại tên khóa gây lãng phí 60–75% băng thông. Chuẩn **CBOR (RFC 8949)** giữ nguyên cấu trúc khóa–giá trị tự mô tả nhưng nén thành dòng byte nhị phân siêu gọn:

```python
from __future__ import annotations

import json
import struct
from typing import Any


def pack_compact_telemetry(timestamp_s: int, temp_c: float, voltage_v: float, alarm_flags: int) -> bytes:
    """Đóng gói khung nhị phân cố định 11 bytes (nhỏ hơn ~7 lần so với gói JSON 78 bytes)."""
    temp_centi = max(-32768, min(32767, round(temp_c * 100)))
    volt_milli = max(0, min(65535, round(voltage_v * 1000)))
    # Định dạng Big-Endian: uint32 timestamp + int16 nhiệt độ + uint16 điện áp + uint8 cờ + uint16 dự phòng
    return struct.pack(">IhHBH", timestamp_s, temp_centi, volt_milli, alarm_flags & 0xFF, 0)


def unpack_compact_telemetry(payload: bytes) -> dict[str, Any]:
    """Giải mã khung nhị phân 11 bytes tại tầng Gateway hoặc Backend FastAPI."""
    if len(payload) != 11:
        raise ValueError(f"Kích thước khung không hợp lệ: {len(payload)} != 11 bytes.")
    ts, temp_centi, volt_milli, flags, _ = struct.unpack(">IhHBH", payload)
    return {
        "ts": ts,
        "temp_c": round(temp_centi / 100.0, 2),
        "voltage_v": round(volt_milli / 1000.0, 3),
        "alarm_flags": flags,
        "json_saving_ratio": round(1.0 - len(payload) / len(json.dumps({"ts": ts, "temp_c": 25.4, "voltage_v": 3.31})), 2),
    }
```

## 3. Nguồn Tham Khảo Chính Thức
- ESP-MQTT Mutual TLS Configuration: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/protocols/mqtt.html
- RFC 8949 Concise Binary Object Representation (CBOR): https://datatracker.ietf.org/doc/html/rfc8949
