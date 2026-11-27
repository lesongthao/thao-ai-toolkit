# Cẩm Nang Giám Sát Hệ Thống & Đo Đạc (Prometheus & Grafana)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Khả năng quan sát hệ thống (Observability):** Thu thập toàn diện 3 trụ cột thông tin của hệ thống: Chỉ số định lượng (Metrics), Nhật ký hoạt động (Logs), và Truy vết phân tán (Distributed Traces).
- **Prometheus:** Cơ sở dữ liệu chuỗi thời gian (Time-Series DB) định kỳ kéo (Pull Model) các chỉ số đo đạc từ máy chủ, vi điều khiển và card GPU qua cổng HTTP `/metrics`.
- **Grafana:** Bảng điều khiển trực quan hóa (Dashboard) hiển thị biểu đồ nhiệt độ GPU, lưu lượng mạng, số yêu cầu mỗi giây (RPS) và gửi cảnh báo tức thì qua Telegram khi hệ thống quá tải.
- **Ẩn dụ đời sống:** Giống như bảng đồng hồ taplo trên xe ô tô: cho tài xế biết ngay lập tức vận tốc hiện tại, nhiệt độ nước làm mát động cơ và mức pin còn lại.

## 2. Kiến Trúc Luân Chuyển Dữ Liệu Đo Đạc
```text
[Ứng dụng Python / C++ / ESP32] ──> Phát luồng [Endpoint /metrics]
                                                      │ (Kéo định kỳ 5s / Pull)
                                                      ▼
                                       [Prometheus Server (TSDB)]
                                                      │
                                                      ▼
                                       [Grafana Visual Dashboard]
                                                      │
                                       (Gửi cảnh báo ngưỡng / Alerting)
                                                      ▼
                                       [Kênh Telegram / Zalo / Email]
```

## 3. Mẫu Code Phát Chỉ Số Đo Đạc Bằng Python Prometheus Client
```python
from prometheus_client import start_http_server, Counter, Gauge, Histogram
import time

# Khởi tạo các bộ đo chỉ số chuẩn
REQUEST_COUNT = Counter('api_requests_total', 'Tổng số yêu cầu API tiếp nhận', ['method', 'endpoint'])
GPU_TEMPERATURE = Gauge('edge_gpu_temperature_celsius', 'Nhiệt độ hiện tại của GPU (°C)')
INFERENCE_LATENCY = Histogram('ai_inference_duration_seconds', 'Thời gian suy luận mô hình AI (giây)')

def process_camera_ai_inference():
    """Hàm giả lập suy luận camera và cập nhật chỉ số đo đạc Prometheus."""
    REQUEST_COUNT.labels(method='POST', endpoint='/infer').inc()
    
    start_time = time.time()
    # Giả lập suy luận AI
    time.sleep(0.025) 
    duration = time.time() - start_time
    
    INFERENCE_LATENCY.observe(duration)
    GPU_TEMPERATURE.set(58.5) # Cập nhật nhiệt độ GPU đo được

if __name__ == '__main__':
    # Mở cổng 9090 phát chỉ số cho Prometheus kéo về
    start_http_server(9090)
    while True:
        process_camera_ai_inference()
        time.sleep(1.0)
```

## 4. Tiêu Chuẩn Thực Chiến
- Luôn cấu hình cảnh báo (Alertmanager) khi nhiệt độ GPU vượt ngưỡng $80^\circ C$ hoặc tỷ lệ lỗi HTTP 5xx vượt quá 1% trong 5 phút.
- Gắn nhãn đa chiều (Labels) khoa học để dễ dàng phân tích lát cắt theo từng bãi đỗ xe (`camera_id="CAM_B1_01"`).\n
