# Cẩm Nang Toàn Vẹn Tín Hiệu & Mạch In Cao Tần (Signal Integrity)

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Toàn vẹn tín hiệu (Signal Integrity - SI):** Khả năng tín hiệu điện truyền từ chân phát (Driver) tới chân nhận (Receiver) mà vẫn giữ nguyên hình dạng sóng vuông sắc nét, không bị méo mó, rung lắc (Jitter) hay phản xạ.
- **Ẩn dụ đời sống:** Giống như bạn nói chuyện qua một đường ống nước: nếu ống nhẵn và thẳng, đầu kia nghe tiếng rất trong; nếu ống bị gấp khúc sắc nhọn hoặc đổi đường kính đột ngột, âm thanh sẽ bị dội ngược lại tạo thành tiếng vang hỗn loạn lấn át giọng nói.
- **Đường truyền vi sai (Differential Pair):** Cặp hai đường mạch song song mang hai tín hiệu ngược pha nhau ($V^+$ và $V^-$). Khi có nhiễu sóng bên ngoài tác động, cả hai dây cùng chịu chung một lượng nhiễu, bộ thu ở đầu kia chỉ cần lấy hiệu số $(V^+ - V^-)$ là triệt tiêu hoàn toàn nhiễu môi trường.

## 2. Quy Tắc Đi Dây Vi Sai Chuẩn Mực (USB 3.0, PCIe, Gigabit Ethernet)
| Thông số kỹ thuật | Quy chuẩn thiết kế | Lý do kỹ thuật |
| :--- | :--- | :--- |
| **Trở kháng vi sai** | $90\Omega \pm 10\%$ (USB), $100\Omega$ (Ethernet/PCIe) | Phù hợp với đặc tính đường truyền, chống sóng phản xạ |
| **Lệch pha chiều dài (Skew)** | Lệch không quá $0.15mm$ ($5 mils$) | Đảm bảo tín hiệu hai dây đến cùng một thời điểm |
| **Độ uốn cong góc** | Uốn cong góc tròn hoặc $45^\circ$ | Tránh tích tụ điện tích và đột biến trở kháng tại góc $90^\circ$ |
| **Mặt phẳng tham chiếu** | Đi liền mạch trên mặt đất GND liên tục | Tránh làm đứt gãy đường hồi tiếp dòng điện (Return Path) |

## 3. Công Thức Tính Trở Kháng Đặc Tính Dải Dẫn Microstrip
$$Z_0 \approx \frac{87}{\sqrt{\epsilon_r + 1.41}} \ln \left( \frac{5.98 h}{0.8 w + t} \right)$$
*Trong đó: $h$ là độ dày điện môi, $w$ là độ rộng đường mạch, $t$ là độ dày lá đồng, $\epsilon_r$ là hằng số điện môi tương đối (với FR4 xấp xỉ 4.4).*

## 4. Tiêu Chuẩn Thực Hành Trong Altium / KiCad
- Luôn sử dụng bộ lọc chiều dài (Length Tuning / Accordion) ở ngay gần vị trí phát sinh lệch chiều dài nhất.
- Cách ly đường cao tần với đường tín hiệu tương tự bằng quy tắc $3W$ (khoảng cách giữa hai tâm đường mạch tối thiểu bằng 3 lần độ rộng đường mạch).
