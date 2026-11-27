# Cẩm Nang Lập Lịch Luồng Dữ Liệu Lớn Apache Airflow

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Đồ thị có hướng không chu trình (Directed Acyclic Graph - DAG):** Khung lập lịch và điều phối các tác vụ kỹ thuật dữ liệu (ETL / ELT) phức tạp theo một trình tự thời gian nghiêm ngặt.
- **Ẩn dụ đời sống:** Giống như một công thức nấu ăn chuyên nghiệp: bạn phải vo gạo và cắm cơm trước (Bước 1), trong lúc đó xào thịt bò (Bước 2), và chỉ khi cả cơm lẫn thịt chín thì mới dọn ra bàn ăn (Bước 3); nếu nồi cơm bị sống (lỗi), hệ thống sẽ nấu lại (Retry) mà không dọn món ăn hỏng lên bàn.

## 2. Cấu Trúc Luồng Thu Thập & Xử Lý Dữ Liệu Bãi Đỗ Xe
```text
[1. Kéo log camera từ trạm biên] ──> [2. Tiền xử lý & Khử nhiễu OCR]
                                                    │
                                                    ▼
[4. Gửi báo cáo doanh thu ngày] <── [3. Nạp vào Data Warehouse ClickHouse]
```

## 3. Mẫu Khai Báo DAG Chuẩn Bằng Python (Airflow 2.x)
```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {
    'owner': 'thao_data_engineer',
    'depends_on_past': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

def extract_sensor_logs():
    print("Đang tải dữ liệu cảm biến từ trạm biên...")

def transform_and_aggregate():
    print("Đang tổng hợp lưu lượng xe ra vào bãi...")

with DAG(
    dag_id='daily_parking_telemetry_pipeline',
    default_args=default_args,
    schedule_interval='@daily',
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=['iot', 'vinparking'],
) as dag:

    task_extract = PythonOperator(
        task_id='extract_logs_from_edge',
        python_callable=extract_sensor_logs,
    )

    task_transform = PythonOperator(
        task_id='aggregate_telemetry_data',
        python_callable=transform_and_aggregate,
    )

    task_extract >> task_transform # Xác định thứ tự phụ thuộc
```

## 4. Tiêu Chuẩn Vận Hành
- Luôn đặt cờ `catchup=False` để tránh việc Airflow chạy dồn dập hàng trăm tác vụ trong quá khứ khi kích hoạt lại DAG cũ.
- Thiết lập chính sách thử lại thông minh (`retries=3`, `retry_delay=5m`) để xử lý các sự cố mạng tạm thời.\n
