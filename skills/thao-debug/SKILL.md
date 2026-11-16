---
name: thao-debug
description: "Điều tra lỗi tái hiện được, kiểm thử thất bại hoặc hành vi sai; dùng khi cần tìm nguyên nhân và kiểm chứng bản sửa."
---

# Điều tra lỗi theo bằng chứng

1. Ghi thao tác tái hiện, kết quả mong đợi và kết quả thật. Thu thập lỗi đầy đủ nhưng che bí mật.
2. Xác định interpreter, thư mục chạy và phiên bản liên quan. Lỗi import không tự chứng minh thiếu package; kiểm tra đúng môi trường trước.
3. Đọc đường đi dữ liệu và đặt một giả thuyết có thể bác bỏ. Dùng log/snippet/debugger nhỏ để kiểm tra.
4. Sửa tại nơi gây lỗi với phạm vi nhỏ; chạy lại thao tác ban đầu và kiểm tra hồi quy liên quan.
5. Báo nguyên nhân, thay đổi, lệnh/kết quả thật và giới hạn.

Nếu nhiều lần sửa không tạo thêm bằng chứng, dừng chỉnh và tóm tắt điều đã loại trừ; không tự reset hoặc xóa công việc.
Xem [quy trình phân biệt nguyên nhân](references/diagnosis.md) khi lỗi liên quan môi trường, network hoặc trạng thái.
