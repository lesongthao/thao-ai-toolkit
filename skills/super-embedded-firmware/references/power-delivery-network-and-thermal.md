# Cẩm Nang Mạng Phân Phối Nguồn & Tản Nhiệt (PDN & Thermal Design)

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Mạng phân phối nguồn (Power Delivery Network - PDN):** Toàn bộ đường dẫn vật lý mang dòng điện từ nguồn cung cấp (Pin, Bộ đổi nguồn) tới từng chân cấp nguồn của vi điều khiển, GPU hoặc FPGA.
- **Trở kháng mục tiêu (Target Impedance):** Mức trở kháng tối đa mà mạng nguồn được phép có trên toàn dải tần số hoạt động để điện áp không bị sụt áp quá mức quy định khi chip đột ngột chuyển trạng thái tiêu thụ dòng lớn.
- **Ẩn dụ đời sống:** Giống như hệ thống cấp nước cứu hỏa của tòa nhà: khi tất cả vòi nước cùng mở đột ngột, áp lực nước không được tụt xuống; các tụ điện giải ghép (Decoupling Capacitors) đóng vai trò như những bồn chứa nước nhỏ đặt ngay cạnh từng vòi để cấp nước tức thì.

## 2. Công Thức Trở Kháng Mục Tiêu Của Mạng PDN
$$Z_{target} = \frac{V_{supply} \times \Delta V_{allowed}}{\Delta I_{transient}}$$
*Ví dụ: Nguồn cấp vi xử lý $1.2V$, độ sụt áp cho phép $3\% = 0.036V$, dòng chuyển mạch đột ngột $2A \rightarrow Z_{target} = \frac{0.036}{2} = 0.018\Omega = 18m\Omega$.*

## 3. Chiến Lược Đặt Tụ Giải Ghép Đa Tầng (Decoupling Hierarchy)
```
[Nguồn Buck SMPS chính]
          │
  (Tần số thấp < 100 kHz) ──> [Tụ nhôm / Polymer 100uF - 470uF]
          │
  (Tần số trung bình 1 - 10 MHz) ──> [Tụ gốm MLCC 10uF - 1uF]
          │
  (Tần số cao > 100 MHz) ──> [Tụ siêu nhỏ 100nF - 1nF (Đặt sát chân chip < 2mm)]
          │
      [Chân cấp nguồn VDD của MCU / FPGA]
```

## 4. Quy Tắc Tản Nhiệt Cho Chip Công Suất Lớn
- Bố trí ma trận các lỗ tản nhiệt (Thermal Vias) đường kính $0.3mm$ ngay dưới đệm nhiệt (Exposed Pad) của chip để dẫn nhiệt xuống mặt phẳng đồng ở lớp dưới.
- Giữ mật độ dòng điện qua đường mạch đồng dưới mức $1A / mm$ đối với đồng dày $1oz$ để tránh tăng nhiệt độ đường mạch quá 10 độ C.
