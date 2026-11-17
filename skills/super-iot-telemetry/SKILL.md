---
name: super-iot-telemetry
description: "Hệ thống IoT công nghiệp & truyền dữ liệu cảm biến đàn hồi: MQTT over mTLS (X.509), nén nhị phân CBOR/Protobuf, hàng đợi ngoại tuyến LittleFS, cập nhật OTA 2-bank tự rollback, ThingsBoard/EMQX, LoRaWAN và OPC UA."
---
# super-iot-telemetry

- Chọn chính sách lưu đệm hoặc lược bỏ gói tin theo giá trị dữ liệu và chu kỳ ghi bền của bộ nhớ Flash.
- OTA bắt buộc kiểm tra chữ ký, điện áp nguồn, phân vùng kép và điều kiện tự lùi bản khi mất kết nối sau khởi động.
- Kiểm chứng kịch bản đứt mạng, gói tin đến trễ hoặc trùng lặp bằng khóa định danh bản tin.

## Tham khảo theo nhu cầu

- [Hướng Dẫn Kết Nối MQTT & Đọc Cảm Biến Trên ESP32 Chuẩn Mực](references/esp32-mqtt-telemetry.md)
- [Cẩm Nang Giao Thức Mạng Tầm Xa LoRaWAN Công Nghiệp](references/lorawan-industrial-telemetry.md)
- [Bảo Mật MQTT Hai Chiều (mTLS X.509) & Nén Gói Tin Nhị Phân CBOR / Protobuf](references/mqtt-mtls-cbor-protobuf-security.md)
- [Cẩm Nang Chuẩn Truyền Thông Công Nghiệp OPC UA](references/opc-ua-industrial-automation.md)
- [Cập Nhật Firmware Từ Xa (OTA) An Toàn Với Cơ Chế Tự Động Lùi Bản (Rollback)](references/ota-dual-bank-rollback-safe.md)
- [Cơ Chế Lưu Đệm Flash (Offline Storage) & Đồng Bộ Bù Dữ Liệu IoT](references/resilient-mqtt-offline-storage.md)
- [Chuẩn Hóa Bản Tin Telemetry Gửi Lên ThingsBoard & EMQX Cloud](references/thingsboard-emqx-telemetry-schema.md)
