# Xích Markov & Tối Ưu Quyết Định Theo Giá Trị Kỳ Vọng (+EV)

> Nguồn tham chiếu: [Introduction to Probability (Grinstead & Snell) — Absorbing Markov Chains](https://math.dartmouth.edu/~prob/prob/prob.pdf)

## 1. Xích Markov Hấp Thụ (*Absorbing Markov Chain*) cho Bài Toán Bàn Cờ / Quỹ Hữu Hạn
Với không gian trạng thái rời rạc kích thước nhỏ (ví dụ bàn cờ `N = 28` ô, bước đi xúc xắc `1..6` đều xác suất `1/6`), không cần ước lượng mù bằng mô phỏng Monte-Carlo:
- Gom các trạng thái đang chuyển tiếp thành ma trận chuyển $Q \in \mathbb{R}^{t \times t}$ và các trạng thái đích hấp thụ (*Jackpot*, *Mini*, *Phạt*) thành $R$.
- Giải trực tiếp hệ phương trình tuyến tính chính xác $(I - Q) \mathbf{v} = \mathbf{r}$ để thu được:
  - Xác suất chạm chính xác ô mục tiêu trong đúng 1 bước (`Sniper 1-Roll`: $1/6 = 16.67\%$ so với phân bố đều $3.57\%$, lợi thế $4.67\times$).
  - Ma trận kỳ vọng tích lũy *Fundamental Matrix* $N = (I - Q)^{-1}$ cho số bước trung bình tới đích từ mọi ô hiện tại.

## 2. Công thức Giá Trị Kỳ Vọng Thực Tế (*Net Expected Value +EV*)
Một mô hình dự báo xác suất thắng $p$ cao chưa đủ ra quyết định có lãi nếu bỏ qua **thị phần cạnh tranh (*Spin Share*)** và **độ trễ mạng máy chủ (*Server Lag*)**:

$$\mathbb{E}[\text{Profit}] = p_{\text{calibrated}} \cdot \text{Share}(\text{rate}, \text{lag}) \cdot \text{GrossPool} - \text{Cost}(\text{step})$$

1. **Điều chỉnh độ trễ phản hồi (`server_lag`):** Khi nhiều tác nhân cùng bắn vào cuối chu kỳ, xác suất gói tin của ta đến máy chủ trước gói *RESET* phụ thuộc trực tiếp vào độ trễ thực đo (`P50 / P90 ms`). Phải trừ hao vùng an toàn trần quỹ chứ không đợi sát điểm tối đa.
2. **Định cỡ bước đặt & Ngưỡng dừng cứng (*Bankroll & Hard Stop*):** Tách rõ ngân sách phiên tối đa, cờ dừng lỗ khi trạng thái đổi chiều (*RELOCKED*), và kiểm tra *Walk-Forward Out-of-Sample* đường cong +EV theo từng dải điểm vào lệnh.
3. **Kỷ luật giả lập vs Thực nghiệm:** Mọi bài chạy mô phỏng chiến lược trên lịch sử (`replay`) chỉ đại diện cho phân phối đã thu thập; mọi thông số `server_lag` và `rate` phải đo trực tiếp từ dữ liệu *telemetry* thật chứ không giả định hằng số.
