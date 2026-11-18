# Quy Chuẩn Sơ Đồ Mermaid Kiến Trúc, Giao Thức & Phần Cứng (0 Lỗi Cú Pháp)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Mermaid.js Specification](https://github.com/mermaid-js/mermaid/tree/e5fdf81d222d9e011ca75d9e4363f3bd7bf99616)

---

## 1. Năm Quy Tắc Sống Còn Chống Vỡ Hình Trên GitHub & VS Code

1. **Bọc dấu ngoặc kép `""` cho mọi nhãn có ký tự đặc biệt:** Hễ trong nhãn có dấu ngoặc đơn `()`, ngoặc vuông `[]`, dấu hai chấm `:`, dấu gạch chéo `/` hoặc đơn vị đo, **bắt buộc** viết `id["Cảm biến INA219 (I2C 0x40)"]`. Viết trần `id[Cảm biến INA219 (I2C 0x40)]` sẽ làm trình dựng Mermaid báo lỗi cú pháp ngay lập tức!
2. **Chỉ dùng 6 loại sơ đồ ổn định nhất:** `flowchart TD` / `flowchart LR`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`, `xychart-beta`. Tránh các loại thử nghiệm dễ lỗi phiên bản như `mindmap`, `timeline`, `quadrantChart`, `c4Context`.
3. **Không nhồi quá 15 nút trong một hình:** Nếu hệ thống lớn, tách thành 1 sơ đồ tổng quan cấp hệ thống (`flowchart LR`) và 1 sơ đồ chi tiết luồng bản tin (`sequenceDiagram`).
4. **Không nhúng thẻ HTML (`<br/>`, `<b>`) vào nhãn nút:** Dùng ký tự xuống dòng tự nhiên trong chuỗi ngoặc kép hoặc tách nhãn ngắn gọn dưới 6 từ.
5. **Tương phản tốt trên cả nền Sáng và Tối:** Nếu tô màu bằng `classDef`, luôn khai báo đồng thời cả `fill`, `stroke` và `color` (màu chữ đậm rõ trên nền nhạt).

---

## 2. Mẫu Sơ Đồ Phân Tầng Hệ Thống AI – Edge – Nhúng (`flowchart LR`)

```mermaid
flowchart LR
    subgraph EdgeNode["Thiết Bị Biên ESP32-S3 (3.3V)"]
        S1["Cảm biến dòng & áp (INA219)"] --> MCU["Tác vụ FreeRTOS (100Hz)"]
        MCU --> Q["Hàng đợi ngoại tuyến (LittleFS)"]
    end

    subgraph Backend["Máy Chủ Trung Tâm (FastAPI)"]
        MQTT["EMQX Broker (mTLS :8883)"] --> API["Bộ giải mã CBOR & Cảnh báo"]
        API --> DB[("SQLite WAL / PostgreSQL")]
    end

    Q -- "Gói tin CBOR nén" --> MQTT
    API -- "WebSocket JSON" --> UI["Bảng điều khiển Giám sát (React)"]

    classDef hw fill:#ecfdf5,stroke:#059669,color:#064e3b,stroke-width:1.5px;
    classDef srv fill:#eff6ff,stroke:#2563eb,color:#1e3a8a,stroke-width:1.5px;
    class S1,MCU,Q hw;
    class MQTT,API,DB,UI srv;
```

---

## 3. Mẫu Sơ Đồ Trình Tự Giao Thức & Kiểm Tra Lũy Đẳng (`sequenceDiagram`)

Dùng cho luồng xác thực JWT, vòng lặp gọi công cụ của AI Agent, hoặc cập nhật phần mềm từ xa (*OTA Dual-Bank*):

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Thiết bị ESP32
    participant Srv as Máy chủ OTA (HTTPS)
    participant BankB as Phân vùng OTA_1 (Dự phòng)

    Dev->>Srv: GET /firmware/latest?current=1.2.0
    Srv-->>Dev: 200 OK (v1.3.0, kích thước, chữ ký SHA-256)
    Dev->>BankB: Ghi từng khối 4KB & đối chiếu mã băm
    BankB-->>Dev: Xác nhận chữ ký hợp lệ
    Dev->>Dev: Đặt cờ khởi động thử (PENDING_VERIFY) & Khởi động lại
    alt Tự kiểm tra cảm biến & MQTT thành công trong 30 giây
        Dev->>Dev: Khóa xác nhận phân vùng mới (esp_ota_mark_app_valid)
    else Treo máy do lỗi hoặc mất kết nối
        Dev->>Dev: Watchdog tự quay về bản v1.2.0 an toàn (Rollback)
    end
```

---

## 4. Mẫu Máy Trạng Thái Phần Cứng / Tác Tử AI (`stateDiagram-v2`)

Tuyệt vời để mô tả vòng lặp *ReAct Agent*, bộ quản lý pin *BMS*, hoặc trạng thái kết nối camera RTSP:

```mermaid
stateDiagram-v2
    [*] --> KhoiDong
    KhoiDong --> GiamSatBinhThuong : Cảm biến đạt chuẩn (3.2V - 4.2V)
    GiamSatBinhThuong --> CanhBaoNhiet : Nhiệt độ >= 45°C
    CanhBaoNhiet --> GiamSatBinhThuong : Nhiệt độ < 42°C (Trễ Hysteresis 3°C)
    CanhBaoNhiet --> NgatKhanCap : Nhiệt độ >= 55°C hoặc Áp < 3.0V
    NgatKhanCap --> ChoXacNhanThuCong : Đã ngắt rơ-le bảo vệ tải
    ChoXacNhanThuCong --> KhoiDong : Kỹ thuật viên bấm Reset an toàn
```
