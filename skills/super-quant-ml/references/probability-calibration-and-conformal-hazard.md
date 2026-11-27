# Hiệu Chuẩn Xác Suất (Platt / Temperature), Conformal & Mô Hình Hazard

> Nguồn tham chiếu: [A Gentle Introduction to Conformal Prediction (Angelopoulos & Bates)](https://arxiv.org/abs/2107.07511) · [Scikit-learn Probability Calibration](https://scikit-learn.org/stable/modules/calibration.html)

## 1. Vì sao không được dùng điểm thô làm xác suất?
Các mô hình cây tăng cường (*GBDT/XGBoost*) và mạng nơ-ron phân loại nhị phân/đa lớp thường bị **tự tin thái quá (*Overconfident*)**: đầu ra `0.95` thực tế chỉ đúng `~0.72`. Khi kết hợp nhiều tầng lọc hoặc tính giá trị kỳ vọng tiền tệ (`+EV`), xác suất lệch làm hỏng hoàn toàn quyết định tối ưu.

| Kỹ thuật hiệu chuẩn | Khi nào dùng | Nguyên tắc chống quá khớp (*Overfit*) |
| :--- | :--- | :--- |
| **Platt Scaling** | Đầu ra cây GBDT/MIL một chiều trên tập nhỏ/vừa (`P = 1 / (1 + exp(a*z + b))`) | Bắt buộc fit $(a, b)$ trên tập **OOF Validation** tách biệt khỏi tập đã fit cây Stage 1 |
| **Temperature Scaling** | Mạng nơ-ron đa lớp (`softmax(logits / T)`) | Chỉ 1 tham số $T > 0$ tối ưu theo NLL trên tập Val: giữ nguyên thứ tự hạng `argmax` và `PR-AUC` |
| **Weighted / Split Conformal** | Cần khoảng tin cậy phân phối tự do $1 - \alpha$ trên chuỗi có *Drift* | Đánh trọng số suy giảm theo thời gian cho phần dư hiệu chuẩn để thích nghi dịch chuyển phiên ngày/đêm |

## 2. Mô hình Sống Còn Rời Rạc (*Discrete-Time Survival Hazard*)
Thay vì chỉ đoán nhị phân *"có/không"*, mô hình Hazard dự đoán xác suất sự kiện nổ trong cửa sổ $K$ bước tới ($P(T \le t + \Delta \mid T > t)$) dựa trên trạng thái tích lũy hiện tại:
1. **Lọc sạch chu kỳ đầu vào:** Loại các chu kỳ lỗi mất gói chốt hoặc trễ đồng bộ đảo thứ tự thời gian trước khi trích mẫu 5s/15s.
2. **Kết hợp Newton-IRLS L2 (ổn định mượt trên mẫu hiếm) + GBDT Stumps nông:** Giữ độ sâu cây nhỏ để tránh học thuộc nhiễu của từng chu kỳ đơn lẻ.
3. **Khóa trạng thái vật lý (*Domain Invariant Guard*):** Khi điều kiện vật lý bị đặt lại (ví dụ sự kiện phụ rút quỹ khiến tổng tích lũy tụt dưới ngưỡng sàn mở khóa `10.000`), hệ trạng thái phải khóa tín hiệu kích hoạt (`RELOCKED`) bất kể xác suất mô hình trước đó cao tới đâu.

```text
[Mẫu trạng thái t] ──► (Kiểm tra điều kiện vật lý sàn mở khóa) ──► ĐẠT ──► [IRLS + Stumps] ──► [Platt OOF] ──► P(nổ <= 30s) + Khoảng Conformal
                               │
                             CHƯA ĐẠT ──► [RELOCKED: Khóa hành động trả phí]
```

## 3. Thước đo chất lượng bắt buộc
- Không chỉ báo `ROC-AUC`: bổ sung **PR-AUC** (khi lớp dương hiếm), **Brier Score** và **ECE (*Expected Calibration Error*)** để xác minh xác suất dự báo khớp tần suất thực nghiệm.
