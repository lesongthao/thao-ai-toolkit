# Cẩm Nang Xử Lý Dòng Dữ Liệu Phân Tán (Kafka & Flink)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Hệ thống xử lý dòng dữ liệu (Real-time Stream Processing):** Khả năng tiếp nhận, xử lý và phân tích hàng triệu gói tin dữ liệu cảm biến đo xa mỗi giây ngay khi sự kiện vừa xảy ra mà không cần chờ lưu xuống đĩa cứng.
- **Ẩn dụ đời sống:** Xử lý lô (Batch Processing) giống như việc gom rác cả tuần rồi mới đem đi xử lý một lần; Xử lý dòng (Stream Processing) giống như một dòng sông cuộn chảy liên tục qua một nhà máy thủy điện: nước chảy đến đâu thì turbin phát điện ngay đến đó.
- **Cam kết xử lý duy nhất một lần (Exactly-Once Semantics - EOS):** Cơ chế kết hợp giữa cơ chế khôi phục Checkpoint của Apache Flink và cơ chế ghi giao dịch phân tán (Two-Phase Commit) của Kafka để đảm bảo không một gói tin nào bị mất hoặc bị tính trùng lặp hai lần.

## 2. Kiến Trúc Luân Chuyển Dữ Liệu Từ Xe Tự Hành Về Trạm Giám Sát
```text
[Hàng ngàn xe bãi đỗ & cảm biến IoT]
                   │
                   ▼ (MQTT Gateway)
  [Cụm phân tán Apache Kafka (Partitioned Topics)]
                   │
                   ▼ (Kafka Consumer Stream)
  [Động cơ xử lý dòng Apache Flink (Stateful Windows)]
    ├──> Tính toán vận tốc trung bình theo cửa sổ trượt 10 giây
    ├──> Phát hiện tức thì va chạm bất thường (Anomaly Alert)
    └──> Ghi kết quả tổng hợp xuống Time-Series DB (TimescaleDB)
```

## 3. Mẫu Khởi Tạo Flink Streaming Job Bằng PyFlink
```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.window import TumblingProcessingTimeWindows
from pyflink.common.time import Time
from pyflink.common.typeinfo import Types

def run_stream_telemetry_job():
    """Khởi tạo luồng xử lý dữ liệu đo xa nhiệt độ tức thì bằng Apache Flink."""
    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_parallelism(4)
    
    # Nạp luồng dữ liệu giả lập từ cảm biến nhiệt độ
    data_stream = env.from_collection(
        collection=[("CAM_01", 38.5), ("CAM_02", 42.1), ("CAM_01", 39.0)],
        type_info=Types.ROW([Types.STRING(), Types.FLOAT()])
    )
    
    # Gom nhóm theo mã camera và tính trung bình trong cửa sổ thời gian 5 giây
    aggregated_stream = data_stream \
        .key_by(lambda row: row[0]) \
        .window(TumblingProcessingTimeWindows.of(Time.seconds(5))) \
        .reduce(lambda r1, r2: (r1[0], (r1[1] + r2[1]) / 2.0))
        
    aggregated_stream.print()
    env.execute("Telemetry_Realtime_Stream_Processor")
```

## 4. Tiêu Chuẩn Chống Tràn Bộ Đệm (Backpressure Management)
- Thiết lập cơ chế kiểm soát áp lực ngược (Reactive Backpressure) giữa Flink và Kafka để tự động hãm tốc độ đọc khi hệ thống phân tích phía sau bị quá tải.
- Luôn lưu trữ điểm phục hồi trạng thái (Savepoints) lên dịch vụ lưu trữ phân tán bền vững như MinIO hoặc AWS S3.
