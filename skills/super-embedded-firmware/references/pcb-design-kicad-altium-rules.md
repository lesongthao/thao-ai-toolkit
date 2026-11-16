# Quy Chuẩn Thiết Kế Mạch In (PCB Design Rules) Trên Altium Designer & KiCad

> **Mục tiêu:** Thiết kế mạch in nhiều lớp (4 - 6 Layer) chuẩn công nghiệp cho vi điều khiển tốc độ cao (ESP32, STM32, ARM) và bộ xử lý AI biên: Kiểm soát trở kháng đường truyền (Impedance Control), phân tầng lớp đất (Ground Plane) và chống suy hao tín hiệu.

---

## 1. Bản Chất Các Lớp Trong Mạch In Đa Tầng (Theo Feynman)

- **Mạch 2 lớp thông thường:** Giống như một **ngã tư đường làng không có cầu vượt**: Dây nguồn, dây tín hiệu và dây mass (GND) cắt chéo nhau lung tung. Khi có tín hiệu xung nhịp cao (Clock 240MHz của ESP32), từ trường phát ra làm méo mó tín hiệu xung quanh $\rightarrow$ Mạch chập chờn, tự khởi động lại ngẫu nhiên!
- **Mạch 4 lớp tiêu chuẩn công nghiệp (Stackup 4-Layer):**
  - **Lớp 1 (Top Layer):** Dành riêng cho linh kiện và đường tín hiệu tốc độ cao.
  - **Lớp 2 (GND Plane):** Một tấm đồng liền khối 100% làm mặt phẳng tham chiếu đất. Nó giống như **một chiếc đệm hấp thụ toàn bộ sóng điện từ**, triệt tiêu nhiễu xuyên âm *(Crosstalk)*!
  - **Lớp 3 (Power Plane):** Tấm đồng cấp nguồn ổn định (3.3V / 5.0V).
  - **Lớp 4 (Bottom Layer):** Đường tín hiệu phụ và đường dây cơ cấu chấp hành (Relay, PWM).

---

## 2. Quy Tắc Đi Dây Vi Sai & Trở Kháng Đường Truyền (Differential Pairs)

Khi đi dây các giao tiếp tốc độ cao như USB D+/D- ($90\Omega$) hoặc Ethernet ($100\Omega$):
1. **Khớp độ dài tuyệt đối (Length Matching):** Độ chênh lệch chiều dài giữa 2 dây vi sai $\Delta L < 0.15\text{mm}$ (dùng kỹ thuật uốn lượn hình con rắn *Meander / Accordion*).
2. **Khoảng cách song song cố định:** Giữ nguyên khoảng cách giữa 2 dây trên toàn bộ chiều dài, không rẽ nhánh $90^\circ$ (chỉ bẻ góc $45^\circ$ hoặc bo tròn cong mềm).

```text
[IC Driver] ====( D+ )====~~~~====> [USB Connector]  (Khớp chiều dài)
            ====( D- )============> 
```

---

## 3. Checklist Kiểm Tra Mạch Trước Khi Xuất File Gerber Gia Công
- [ ] Quy tắc 3W: Khoảng cách giữa 2 đường tín hiệu liền kề $\ge 3 \times$ độ rộng đường dây để chống nhiễu xuyên âm.
- [ ] Không có đường hồi tiếp đất bị đứt gãy *(No Split Ground Plane)*: Đường tín hiệu tốc độ cao phải luôn chạy ngay phía trên một mặt phẳng đồng GND liên tục.
- [ ] Đặt lỗ via tiếp đất *(Stitching Vias)* dọc theo chu vi bo mạch cách nhau $3\text{mm} - 5\text{mm}$ để tạo lồng Faraday chống bức xạ ra ngoài.
