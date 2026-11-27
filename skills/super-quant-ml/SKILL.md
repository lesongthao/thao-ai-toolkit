---
name: super-quant-ml
description: "Khoa học dữ liệu định lượng, chuỗi thời gian và kiểm toán gói ML: chia tập chống rò rỉ (Purged Walk-Forward, Group OOF), hiệu chuẩn xác suất (Platt, Temperature, Conformal), Hazard sống còn, tối ưu Markov/+EV và kiểm toán CRC/SHA-256."
---

# Khoa Học Dữ Liệu Định Lượng, ML Thực Nghiệm & Kiểm Toán Gói (`super-quant-ml`)

Áp dụng cho mọi bài toán bảng, chuỗi thời gian, sự kiện rời rạc (`fo4-soi-cau`) và bộ phân loại nhiều giai đoạn trên video/ảnh (`P-036`).

## 1. Bảng Quyết Định Kiến Trúc (*Zero-Leakage First*)

| Bài toán thực tế | Sai lầm chí mạng | Bắt buộc áp dụng |
| :--- | :--- | :--- |
| Chuỗi thời gian / Sự kiện tuần tự | Chia ngẫu nhiên hoặc chuẩn hóa toàn cục trước split (*Lookahead Bias*) | **Purged & Embargoed Walk-Forward**: mọi *Scaler / Imputer / Calibrator* chỉ fit trong lát cắt quá khứ |
| Dữ liệu có cụm (*clip_id*, *scene*, user) | Tách khung hình cùng video vào cả `train` lẫn `val/test` | **Group / Nested OOF Split**: 100% cùng `group_id` nằm trọn một phía; `overlap === 0` |
| Xác suất ra quyết định / đặt ngưỡng | Dùng thẳng log-odds hoặc điểm cây thô làm xác suất; quên điểm hòa (*ties*) | **OOF Platt / Temperature Scaling** + **Conformal Prediction**; kiểm định `max_fpr` xử lý rõ trường hợp hòa |
| Trò chơi / Quy trình trạng thái hữu hạn | Mô phỏng Monte-Carlo lệch ngẫu nhiên | Giải chính xác hệ phương trình Xích Markov $(I - Q)v = r$ tính *+EV* có trừ độ trễ mạng |

## 2. Quy Trình Kiểm Toán Tự Động (0 Token Rác)
Trước khi đóng gói gửi lên Colab, tích hợp mô hình hoặc chốt số liệu báo cáo, chạy trình kiểm toán tất định thuần stdlib [ml_bundle_audit.py](scripts/ml_bundle_audit.py):

```powershell
# Kiểm tra rò rỉ nhóm & rò rỉ tương lai trên CSV/JSONL trước khi train
python -X utf8 -B skills/super-quant-ml/scripts/ml_bundle_audit.py split --input <du_lieu.csv> --split-col split --group-col clip_id --time-col timestamp

# Kiểm tra CRC32, SHA-256 từng trọng số/tệp và đối khớp workspace cho gói Colab ZIP
python -X utf8 -B skills/super-quant-ml/scripts/ml_bundle_audit.py bundle --target <bundle.zip> --workspace .
```

## Tài liệu tham khảo chuyên sâu
- [Chia Tập Chống Rò Rỉ: Purged Walk-Forward & Nested Group OOF](references/leakage-free-splits-walk-forward-and-group-oof.md)
- [Hiệu Chuẩn Xác Suất (Platt / Temperature), Conformal & Mô Hình Hazard](references/probability-calibration-and-conformal-hazard.md)
- [Xích Markov & Tối Ưu Quyết Định Theo Giá Trị Kỳ Vọng (+EV)](references/markov-chains-and-ev-decision-optimization.md)
