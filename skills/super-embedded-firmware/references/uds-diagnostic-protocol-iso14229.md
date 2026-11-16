# Giao Thức Chẩn Đoán Lỗi Ô Tô UDS (ISO 14229) & Cổng OBD-II

> **Mục tiêu:** Hiểu và lập trình giao tiếp với hệ thống chẩn đoán lỗi trên ô tô *(UDS - Unified Diagnostic Services)* qua cổng OBD-II bằng CAN Bus: Đọc và xóa mã lỗi *(DTC - Diagnostic Trouble Codes)*, đọc dữ liệu đóng băng *(Freeze Frame)* và lập trình flash ECU.

---

## 1. Bản Chất Của Chẩn Đoán UDS (Theo Feynman)

- **Khi xe ô tô nổi đèn "Cá vàng" *(Check Engine)*:** Người thợ sửa xe cắm một chiếc máy quét chẩn đoán vào cổng OBD-II dưới vô-lăng.
- **Quy trình hỏi đáp UDS:** Giống như **bác sĩ khám bệnh hỏi bệnh nhân**:
  - Bác sĩ hỏi dịch vụ `0x19`: *"Anh đang đau ở chỗ nào?"*
  - Hộp ECU trả lời mã DTC: `"P0300 - Phát hiện bỏ lửa ngẫu nhiên ở bu-gi xi-lanh"`.
  - Bác sĩ hỏi dịch vụ `0x22`: *"Lúc bị đau thì nhiệt độ nước làm mát và vòng tua máy là bao nhiêu?"* *(Freeze Frame)*.
  - Hộp ECU trả về các thông số cảm biến lúc tai nạn xảy ra $\rightarrow$ Thợ sửa xe biết chính xác linh kiện nào cần thay!

---

## 2. Bảng Các Mã Dịch Vụ UDS Chuẩn (Service Identifiers - SID)

| Service ID (Hex) | Tên Dịch Vụ Kỹ Thuật | Chức Năng Nghiệp Vụ |
| :---: | :--- | :--- |
| **`0x10`** | DiagnosticSessionControl | Chuyển đổi phiên làm việc: Phiên mặc định (Default), Lập trình (Programming), hoặc Mở rộng (Extended). |
| **`0x19`** | ReadDTCInformation | Đọc danh sách các mã lỗi hiện thời hoặc mã lỗi lịch sử lưu trong bộ nhớ. |
| **`0x14`** | ClearDiagnosticInformation | Xóa sạch bộ nhớ mã lỗi và tắt đèn cảnh báo trên táp-lô. |
| **`0x22`** | ReadDataByIdentifier | Đọc giá trị cảm biến theo mã định danh DID (Ví dụ DID `0xF190`: Đọc số khung VIN của xe). |
| **`0x27`** | SecurityAccess | Mở khóa bảo mật bằng thuật toán Seed & Key trước khi cho phép nạp lại phần mềm ECU. |
| **`0x2E`** | WriteDataByIdentifier | Ghi đè thông số cấu hình vào bộ nhớ EEPROM của xe. |

---

## 3. Cấu Trúc Khung Tin Vận Chuyển ISO-TP (ISO 15765-2)
CAN Bus chỉ gửi được tối đa 8 byte một lần. Để gửi chuỗi số khung xe VIN (17 ký tự):
- Giao thức **ISO-TP** tự động chia nhỏ gói tin thành: Khung đầu tiên *(First Frame - FF)* $\rightarrow$ Khung xác nhận điều khiển luồng *(Flow Control - FC)* $\rightarrow$ Các khung liên tiếp *(Consecutive Frames - CF)*, đảm bảo truyền dữ liệu dài qua CAN hoàn hảo.
