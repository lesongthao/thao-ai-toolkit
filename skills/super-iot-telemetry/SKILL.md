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

---

## 🛡️ Bộ Quy Tắc Bất Biến (IoT Invariants)

1. **Nguyên tắc "Offline-First":** Thiết bị IoT không được phép đứng hình hoặc mất dữ liệu khi mất kết nối mạng. Mọi gói tin telemetry bắt buộc phải được đẩy vào hàng đợi flash (SPIFFS / LittleFS) và tự động đồng bộ bù (flush) khi có mạng trở lại.
2. **Quy tắc an toàn OTA:** Trước khi xác nhận firmware mới là hợp lệ (`esp_ota_mark_app_valid_cancel_rollback()`), thiết bị phải tự chạy kiểm tra:
   - Đã kết nối WiFi thành công.
   - Đã ping được đến MQTT Broker.
   - Đã đọc được ít nhất 1 giá trị cảm biến hợp lệ.  
   *(Nếu sau 60 giây không đạt các điều kiện trên $\rightarrow$ Tự động lùi về phiên bản cũ ngay lập tức).*
