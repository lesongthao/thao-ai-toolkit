# Lập Trình Nhúng Linux: Cây Thiết Bị (Device Tree) & Trình Điều Khiển Thiết Bị (Device Driver)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nắm vững cấu trúc nhân hệ điều hành Linux nhúng *(Embedded Linux)* trên Raspberry Pi, NVIDIA Jetson và máy tính điều khiển xe ô tô: Cấu hình phần cứng bằng Device Tree (`.dts`), viết module nhân Kernel (`.ko`) và giao tiếp phần cứng qua tệp thiết bị ký tự *(Character Device)*.

---

## 1. Bản Chất Cây Thiết Bị (Device Tree) Trong Linux Nhúng (Theo Feynman)

- **Tại sao Linux trên máy tính PC không cần Device Tree?** Máy tính PC có bus PCI/USB tự động phát hiện cắm rút *(Plug & Play)*: cắm chuột vào là BIOS và Windows tự nhận diện nhà sản xuất và địa chỉ.
- **Tại sao hệ thống nhúng (SoC) bắt buộc phải có Device Tree?** Các chip xử lý nhúng (như Allwinner, NXP i.MX, Jetson) có các khối UART, I2C, SPI nằm chết cứng trên bo mạch mà không có khả năng tự khai báo.
- **Device Tree (`.dts`):** Giống như một **bản vẽ mặt bằng kiến trúc**:
  - Nó ghi rõ cho nhân Linux biết: *"Khối I2C số 1 nằm ở địa chỉ bộ nhớ vật lý `0x01C2AC00`, dùng đường ngắt số `IRQs 38`, và đang nối với cảm biến nhiệt độ ở địa chỉ `0x48`!"*.

---

## 2. Mã Mẫu C: Module Nhân Linux Đơn Giản (Linux Kernel Module - LKM)

```c
#include <linux/init.h>
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/fs.h>
#include <linux/uaccess.h>

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Le Song Thao");
MODULE_DESCRIPTION("Module trinh dieu khien phan cung nhung cho he thong xe VinFast");
MODULE_VERSION("1.0");

static int __init vinfast_driver_init(void) {
    printk(KERN_INFO "VinFast Embedded Driver: Khoi tao module nhan thanh cong!\n");
    // Dang ky thiet bi ky tu (Character Device) hoac yeu cau duong ngat phan cung o day
    return 0;
}

static void __exit vinfast_driver_exit(void) {
    printk(KERN_INFO "VinFast Embedded Driver: Giai phong tai nguyen va go bo module.\n");
}

module_init(vinfast_driver_init);
module_exit(vinfast_driver_exit);
```

---

## 3. Không Gian Nhân (Kernel Space) vs. Không Gian Người Dùng (User Space)
- Ứng dụng Python/OpenCV chạy ở **User Space**. Khi muốn bật tắt chân GPIO hoặc đọc camera, nó thực hiện lời gọi hệ thống *(System Call: `open()`, `read()`, `ioctl()`)*.
- Driver trong **Kernel Space** nhận lệnh, kiểm tra an toàn bộ nhớ và trực tiếp ghi vào thanh ghi vật lý của vi xử lý.
