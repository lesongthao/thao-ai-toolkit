---
name: super-iot-telemetry
description: Kỹ thuật xây dựng hệ thống IoT công nghiệp và cảm biến telemetry. Kết nối MQTT/CoAP đàn hồi, cập nhật firmware từ xa (OTA Rollback-safe), lọc nhiễu cảm biến, truyền dữ liệu lên ThingsBoard, EMQX, AWS IoT.
---

# 📡 Super Skill: IoT Telemetry & Industrial Protocols (v2.0)

> **Mục tiêu:** Đảm bảo thiết bị IoT truyền dữ liệu tin cậy qua môi trường mạng chập chờn, tự phục hồi khi mất sóng, nạp firmware từ xa an toàn tuyệt đối (Không bao giờ bị "biến thành cục gạch" - Bricked).

---

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Nghiệp vụ IoT | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **MQTT Client chống rớt mạng & Lọc cảm biến** | `references/esp32-mqtt-telemetry.md` | Tự động kết nối lại khi mất mạng, lọc nhiễu trung vị Median Filter, JSON Telemetry |
| **Lưu đệm Flash Offline & Đồng bộ bù** | `references/resilient-mqtt-offline-storage.md` | Nguyên tắc Offline-First, lưu hàng đợi LittleFS khi mất sóng, tự động flush khi có mạng |
| **Cập nhật Firmware OTA Rollback an toàn** | `references/ota-dual-bank-rollback-safe.md` | Phân vùng 2 Bank (ota_0 / ota_1), tự động quay về bản cũ nếu sau 40s không ping được mạng |
| **Định dạng Telemetry ThingsBoard & EMQX** | `references/thingsboard-emqx-telemetry-schema.md` | Đóng gói JSON chuẩn ts và values, QoS 1 tin cậy, xử lý lệnh điều khiển ngược RPC |
| **Mạng Tầm Xa Công Nghiệp LoRaWAN** | `references/lorawan-industrial-telemetry.md` | Thiết bị Class A/B/C, điều chỉnh tốc độ thích ứng ADR, xác thực OTAA qua ChirpStack |
| **Chuẩn Truyền Thông Nhà Máy OPC UA** | `references/opc-ua-industrial-automation.md` | Mô hình Information Model, xác thực chứng chỉ số X.509, kiến trúc PubSub thời gian thực |

---

## 🛡️ Bộ Quy Tắc Bất Biến (IoT Invariants)

1. **Nguyên tắc "Offline-First":** Thiết bị IoT không được phép đứng hình hoặc mất dữ liệu khi mất kết nối mạng. Mọi gói tin telemetry bắt buộc phải được đẩy vào hàng đợi flash (SPIFFS / LittleFS) và tự động đồng bộ bù (flush) khi có mạng trở lại.
2. **Quy tắc an toàn OTA:** Trước khi xác nhận firmware mới là hợp lệ (`esp_ota_mark_app_valid_cancel_rollback()`), thiết bị phải tự chạy kiểm tra:
   - Đã kết nối WiFi thành công.
   - Đã ping được đến MQTT Broker.
   - Đã đọc được ít nhất 1 giá trị cảm biến hợp lệ.  
   *(Nếu sau 60 giây không đạt các điều kiện trên $\rightarrow$ Tự động lùi về phiên bản cũ ngay lập tức).*
