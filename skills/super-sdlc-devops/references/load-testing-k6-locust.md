# Cẩm Nang Kiểm Thử Tải & Sức Chịu Đựng (k6 & Locust)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Kiểm thử tải (Load Testing & Stress Testing):** Giả lập hàng ngàn người dùng ảo (Virtual Users - VUs) đồng thời gửi yêu cầu vào hệ thống để tìm ra giới hạn chịu đựng tối đa và điểm nghẽn cổ chai (Bottleneck).
- **Ẩn dụ đời sống:** Giống như thử tải một cây cầu mới xây: cho 100 chiếc xe tải chở đầy đất đá cùng chạy lên cầu để đo độ võng; nếu cầu vẫn vững chắc thì xe con chạy qua hàng ngày sẽ an toàn tuyệt đối.
- **k6:** Công cụ kiểm thử hiệu năng cao viết bằng ngôn ngữ Go, thực thi kịch bản bằng JavaScript, tiêu tốn rất ít RAM và CPU của máy kiểm thử.

## 2. Đường Cong Tăng Tải (Ramp-up / Stress Profile)
```text
Tải người dùng (VUs)
   1000 │                    ┌────────────────┐ (Đỉnh tải / Plateau)
        │                   /                      500 │         ┌────────/                            │        /                               \ (Hạ tải / Ramp-down)
      0 └───────┴─────────────────────────────────┴────────> Thời gian
        0 phút    2 phút         5 phút         10 phút
```

## 3. Mẫu Kịch Bản Kiểm Thử Tải API Bằng k6 (JavaScript)
```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 50 },  // Tăng dần lên 50 người dùng trong 30s
    { duration: '1m', target: 200 },  // Đẩy lên 200 người dùng trong 1 phút
    { duration: '20s', target: 0 },   // Hạ tải về 0
  ],
  thresholds: {
    http_req_duration: ['p(95)<200'], // 95% yêu cầu phải phản hồi dưới 200ms
    http_req_failed: ['rate<0.01'],   // Tỷ lệ lỗi phải dưới 1%
  },
};

export default function () {
  const payload = JSON.stringify({
    rfid_card: 'RFID_VIN_9981',
    camera_id: 'CAM_GATE_01',
  });

  const params = {
    headers: { 'Content-Type': 'application/json' },
  };

  const res = http.post('http://localhost:8000/api/v1/barrier/verify', payload, params);

  check(res, {
    'mã phản hồi là 200': (r) => r.status === 200,
    'độ trễ phản hồi < 150ms': (r) => r.timings.duration < 150,
  });

  sleep(0.1);
}
```

## 4. Tiêu Chuẩn Đánh Giá Điểm Nghẽn
- Đánh giá phân vị độ trễ $P_{95}$ và $P_{99}$ thay vì nhìn vào giá trị trung bình (Average) để tránh bị đánh lừa bởi các yêu cầu chạy nhanh.
- Nếu độ trễ đột ngột tăng vọt khi tải tăng, kiểm tra ngay kích thước vùng kết nối cơ sở dữ liệu (Connection Pool Exhaustion).\n
