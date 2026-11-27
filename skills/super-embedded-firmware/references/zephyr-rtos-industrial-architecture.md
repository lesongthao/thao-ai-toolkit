# Cẩm Nang Hệ Điều Hành Nhúng Công Nghiệp Zephyr RTOS

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Hệ điều hành thời gian thực Zephyr (Zephyr RTOS):** Là hệ điều hành nhúng mã nguồn mở của Linux Foundation, được thiết kế cho các thiết bị công nghiệp siêu nhỏ với yêu cầu bảo mật và an toàn tối đa.
- **Ẩn dụ đời sống:** Nếu FreeRTOS giống như một chiếc xe máy đơn giản dễ độ nhưng thiếu trang bị, thì Zephyr RTOS giống như một chiếc xe hơi châu Âu hiện đại: có sẵn hệ thống dây điện quy chuẩn (Device Tree), công tắc tùy biến (Kconfig), và chuẩn bị sẵn túi khí bảo vệ an toàn.
- **Device Tree & Kconfig:** Toàn bộ phần cứng được mô tả bằng ngôn ngữ cấu trúc cây `.dts` tách biệt hoàn toàn khỏi mã nguồn C, giúp chuyển đổi giữa chip ESP32, STM32 và Nordic nRF chỉ trong một nốt nhạc.

## 2. Vòng Đời Tác Vụ Đa Nhiệm Tiền Định (Preemptive Scheduling)
```text
(Tạo mới / Ready) ──> [Đang chạy (Running)] ──> (Ngừng trệ / Blocked)
                             │                       │ (Chờ hàng đợi / Mutex)
                             ▼                       ▼
                     (Bị ngắt ưu tiên cao hơn / Preempted)
```

## 3. Mẫu Khởi Tạo Tuyến Trình Đa Nhiệm Zephyr C
```c
#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>

LOG_MODULE_REGISTER(telemetry_node, LOG_LEVEL_INF);

#define STACK_SIZE 2048
#define THREAD_PRIORITY 7

K_THREAD_STACK_DEFINE(sensor_stack, STACK_SIZE);
struct k_thread sensor_thread_data;

void sensor_thread_entry(void *dummy1, void *dummy2, void *dummy3) {
    while (1) {
        LOG_INF("Đang lấy mẫu dữ liệu từ cảm biến áp suất CAN...");
        k_msleep(100); // Ngủ tiền định 100ms nhường CPU cho tác vụ khác
    }
}

int main(void) {
    LOG_INF("Khởi động hệ thống Zephyr RTOS thành công.");
    k_thread_create(&sensor_thread_data, sensor_stack,
                    K_THREAD_STACK_SIZEOF(sensor_stack),
                    sensor_thread_entry, NULL, NULL, NULL,
                    THREAD_PRIORITY, 0, K_NO_WAIT);
    return 0;
}
```

## 4. Tiêu Chuẩn An Toàn Công Nghiệp
- Luôn kích hoạt bảo vệ tràn ngăn xếp phần cứng (Hardware Stack Overflow Protection) thông qua cờ cấu hình `CONFIG_HW_STACK_PROTECTION=y`.
- Quản lý mã nguồn dự án nhúng bằng công cụ meta-tool `west` chuẩn mực của Zephyr.
