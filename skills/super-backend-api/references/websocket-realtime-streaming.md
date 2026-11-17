# Kênh Truyền Hai Chiều Thời Gian Thực Bằng WebSocket Trong FastAPI

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Truyền dữ liệu telemetry cảm biến xe điện, hình ảnh biển số vừa nhận diện hoặc cảnh báo an ninh tới hàng trăm trình duyệt web cùng lúc với độ trễ dưới 10ms mà không cần trình duyệt phải gọi lại API liên tục *(Polling)*.

---

## 1. Bản Chất WebSocket So Với HTTP Polling (Theo Feynman)

- **HTTP thông thường (Polling):** Giống như một đứa trẻ cứ 1 giây lại giật áo mẹ hỏi: *"Mẹ ơi có thư mới chưa? Có thư mới chưa? Có thư mới chưa?"* $\rightarrow$ Rất mệt cho mẹ (máy chủ bị nghẽn CPU vì hàng triệu câu hỏi vô ích).
- **WebSocket:** Giống như một **đường dây điện thoại nóng đã nhấc máy sẵn**:
  - Hai bên giữ nguyên cuộc gọi mở liên tục.
  - Khi nào có xe vào bãi hoặc cảm biến báo cháy $\rightarrow$ Máy chủ chỉ việc "nói vào mic" một câu là màn hình trình duyệt của anh Thao nhận được tin ngay lập tức!

---

## 2. Mã Mẫu FastAPI: Bộ Quản Lý Kết Nối Đa Thiết Bị (ConnectionManager)

```python
"""Module quản lý kết nối WebSocket và phát tin nhắn đồng loạt (Broadcasting)."""

from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import json

app = FastAPI()


class ConnectionManager:
    """Quản lý danh sách các trình duyệt Web đang kết nối trực tiếp."""

    def __init__(self) -> None:
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast_event(self, event_type: str, data: dict) -> None:
        """Gửi bản tin sự kiện tới tất cả các màn hình đang mở."""
        message = json.dumps({"event": event_type, "payload": data})
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                # Bỏ qua nếu có client bị ngắt mạng đột ngột
                pass


manager = ConnectionManager()


@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Lắng nghe lệnh từ Web (nếu có)
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

---

## 3. Quy Tắc Giữ Kết Nối Sống (Heartbeat / Ping-Pong)
- Các thiết bị mạng trung gian (Router, Firewall) thường tự động ngắt kết nối WebSocket nếu sau 60 giây không có dữ liệu. Do đó, máy chủ định kỳ 30 giây gửi một gói tin `{"type": "ping"}` để giữ đường truyền luôn thông suốt.
