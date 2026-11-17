# Truyền Thông Nối Tiếp UART Tốc Độ Cao & Bộ Đệm Vòng (Ringbuffer)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nhận dữ liệu truyền thông nối tiếp tốc độ cao (Baudrate 115200 - 921600 bps) từ Arduino, cảm biến GPS hoặc máy tính mà không bao giờ bị tràn hàng đợi hay đánh rơi byte dữ liệu *(Zero Byte Drop)*.

---

## 1. Bản Chất Bộ Đệm Vòng (Ringbuffer) (Theo Feynman)

- **Vấn đề bộ đệm thông thường:** Nếu lưu vào mảng cố định, khi mảng đầy thì phải dịch toàn bộ các phần tử về đầu mảng $\rightarrow$ CPU tốn rất nhiều thời gian dịch mảng, trong lúc đó các byte mới truyền tới sẽ bị rơi rụng mất!
- **Giải pháp Ringbuffer:** Giống như một **băng chuyền sushi hình tròn**:
  - Đầu ghi *(Head)*: Byte mới nhận từ UART cứ đặt tiếp vào đĩa trống tiếp theo trên vòng tròn.
  - Đầu đọc *(Tail)*: CPU thong thả gắp từng byte từ đĩa cũ nhất ra xử lý.
  - Khi đầu ghi chạm tới cuối vòng tròn $\rightarrow$ Tự động quay ngoắt về đĩa số 0 để ghi tiếp. Không bao giờ phải dịch mảng một lần nào!

---

## 2. Mã Mẫu C++: Triển Khai Ringbuffer Nhẹ Nhàng Trên Vi Điều Khiển

```cpp
#include <Arduino.h>

template <size_t CAPACITY>
class CircularBuffer {
private:
    uint8_t _buffer[CAPACITY];
    size_t _head = 0;
    size_t _tail = 0;
    size_t _count = 0;

public:
    bool push(uint8_t byte) {
        if (_count >= CAPACITY) {
            return false; // Bộ đệm đầy (Tràn buffer)
        }
        _buffer[_head] = byte;
        _head = (_head + 1) % CAPACITY;
        _count++;
        return true;
    }

    bool pop(uint8_t &byte) {
        if (_count == 0) {
            return false; // Bộ đệm rỗng
        }
        byte = _buffer[_tail];
        _tail = (_tail + 1) % CAPACITY;
        _count--;
        return true;
    }

    size_t available() const {
        return _count;
    }
};

// Khởi tạo bộ đệm vòng 256 byte cho cổng Serial
CircularBuffer<256> uartBuffer;

void receiveUartTask() {
    while (Serial.available() > 0) {
        uint8_t incoming = Serial.read();
        uartBuffer.push(incoming);
    }
}
```

---

## 3. Quy Tắc Đồng Bộ Khi Dùng FreeRTOS
- Khi một Task chuyên đọc UART và một Task chuyên phân tích gói tin cùng truy cập vào buffer: Bắt buộc dùng `xQueue` của FreeRTOS hoặc dùng Mutex với thời gian chờ nhỏ `pdMS_TO_TICKS(5)` để chống xung đột luồng.
