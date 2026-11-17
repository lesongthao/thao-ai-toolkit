# Cẩm Nang Chuẩn Giao Thức Ngữ Cảnh Mô Hình (Model Context Protocol - MCP)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Giao thức ngữ cảnh mô hình (Model Context Protocol - MCP):** Là chuẩn kết nối mở do Anthropic khởi xướng, đóng vai trò như cổng cắm USB-C chung cho toàn bộ thế giới AI.
- **Ẩn dụ đời sống:** Trước đây mỗi thiết bị điện thoại dùng một chân sạc riêng. MCP chính là chuẩn sạc Type-C: bất kỳ Agent nào (Claude, Gemini, Antigravity) cũng có thể cắm vào bất kỳ nguồn dữ liệu hay công cụ nào (PostgreSQL, GitHub, ESP32 Serial) thông qua một ngôn ngữ chuẩn.
- **Phương thức giao tiếp:** Sử dụng chuẩn mã hóa JSON-RPC 2.0 truyền qua đường ống nhập xuất chuẩn (stdio) hoặc luồng sự kiện từ máy chủ (Server-Sent Events - SSE).

## 2. Ba Thành Tố Cốt Lõi Của MCP
1. **Tài nguyên (Resources):** Dữ liệu đọc chỉ xem tương tự file tĩnh (ví dụ: `file:///logs/app.log`, `postgres://schema`).
2. **Công cụ (Tools):** Các hàm có thể thực thi với tham số đầu vào rõ ràng (ví dụ: `send_can_message(bus=0, id=0x123)`).
3. **Mẫu lời nhắc (Prompts):** Các khuôn mẫu câu hỏi được chuẩn hóa sẵn cho người dùng.

## 3. Khung Khởi Tạo MCP Server Bằng Python FastMCP
```python
from mcp.server.fastmcp import FastMCP

# Khởi tạo máy chủ MCP chuyên dụng cho trạm quan trắc IoT
mcp_server = FastMCP(name="Industrial_Telemetry_Server")

@mcp_server.tool()
def read_sensor_telemetry(sensor_id: str) -> dict[str, float | str]:
    """
    Đọc dữ liệu vi khí hậu và trạng thái cảm biến công nghiệp.
    
    Args:
        sensor_id: Mã định danh định tuyến của cảm biến (ví dụ: 'TEMP_CAN_01').
    Returns:
        Từ điển chứa giá trị nhiệt độ độ C và áp suất hPa.
    """
    if not sensor_id.startswith("TEMP_"):
        raise ValueError(f"Định dạng mã cảm biến không hợp lệ: {sensor_id}")
    
    # Trả về kết quả đo đạc thực tế
    return {"sensor": sensor_id, "temperature_c": 26.8, "pressure_hpa": 1013.25}

if __name__ == "__main__":
    mcp_server.run(transport="stdio")
```

## 4. Tiêu Chuẩn Bảo Mật Khi Vận Hành MCP
- Không bao giờ cấp quyền thực thi dòng lệnh trần trụi (`bash -c`) qua công cụ MCP mà không có danh sách trắng (whitelist).
- Luôn kiểm tra tính hợp lệ của schema đầu vào bằng thư viện Pydantic trước khi thực thi lệnh phần cứng.
