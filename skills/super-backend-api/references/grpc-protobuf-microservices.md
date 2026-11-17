# Cẩm Nang Giao Tiếp Vi Dịch Vụ Siêu Tốc gRPC & Protocol Buffers

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Gọi hàm từ xa của Google (gRPC - Google Remote Procedure Call):** Chuẩn giao tiếp nhị phân siêu tốc hoạt động trên nền giao thức HTTP/2, cho phép ứng dụng này gọi trực tiếp hàm của một ứng dụng khác trên máy chủ khác giống như đang gọi hàm nội bộ.
- **Đệm giao thức (Protocol Buffers - Protobuf):** Định dạng tuần tự hóa dữ liệu nhị phân cực nhỏ gọn của Google, thay thế hoàn toàn cho văn bản JSON cồng kềnh.
- **Ẩn dụ đời sống:** JSON giống như một lá thư tay viết bằng chữ dài dòng tốn diện tích; Protobuf giống như mã Morse nhị phân: chỉ truyền các bit số gọn gàng, giúp tăng tốc độ truyền tải gấp 7 đến 10 lần và tiết kiệm tối đa băng thông mạng.

## 2. So Sánh Hiệu Năng: gRPC vs REST JSON
| Tiêu chí | REST API (JSON) | gRPC (Protocol Buffers) |
| :--- | :--- | :--- |
| **Giao thức mạng** | HTTP 1.1 đơn luồng | HTTP/2 đa luồng (Multiplexing) trên 1 kết nối |
| **Định dạng dữ liệu** | Văn bản thô JSON (Cồng kềnh) | Nhị phân nén chặt (Siêu nhẹ) |
| **Kiểm tra kiểu dữ liệu** | Phụ thuộc runtime (Dễ lỗi) | Type-Safety chặt chẽ ngay từ tệp `.proto` |
| **Tốc độ tuần tự hóa** | Chậm (Phải parse text) | Nhanh gấp 10 lần (Đọc bit nhị phân trực tiếp) |

## 3. Tệp Định Nghĩa Giao Diện Dịch Vụ (.proto)
```protobuf
syntax = "proto3";

package telemetry;

service VehicleMonitorService {
  rpc ReportVehicleTelemetry (TelemetryRequest) returns (TelemetryResponse);
}

message TelemetryRequest {
  string vehicle_id = 1;
  float battery_soc = 2;       // Tỷ lệ pin còn lại (0.0 - 100.0%)
  float motor_temperature = 3; // Nhiệt độ động cơ (°C)
  int64 timestamp_ms = 4;
}

message TelemetryResponse {
  bool acknowledged = 1;
  string command = 2; // Ví dụ: "NORMAL" hoặc "REDUCE_POWER"
}
```

## 4. Mẫu Máy Chủ gRPC Bằng Python
```python
import grpc
from concurrent import futures
# Giả sử đã biên dịch từ file proto: import telemetry_pb2, telemetry_pb2_grpc

class VehicleMonitorServicer:
    def ReportVehicleTelemetry(self, request, context):
        print(f"Tiếp nhận telemetry xe: {request.vehicle_id}, Pin: {request.battery_soc}%")
        # Logic cảnh báo nếu pin quá nóng
        cmd = "REDUCE_POWER" if request.motor_temperature > 75.0 else "NORMAL"
        return {"acknowledged": True, "command": cmd}

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    # telemetry_pb2_grpc.add_VehicleMonitorServiceServicer_to_server(VehicleMonitorServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("Máy chủ gRPC đang lắng nghe trên cổng 50051...")
    server.wait_for_termination()
```

## 5. Tiêu Chuẩn Triển Khai
- Sử dụng gRPC cho toàn bộ giao tiếp ngầm giữa các Microservices nội bộ, Camera AI Node và Trạm xử lý trung tâm.
- Giữ giao diện REST/WebSocket ở tầng rìa chỉ để phục vụ giao diện Web người dùng.\n