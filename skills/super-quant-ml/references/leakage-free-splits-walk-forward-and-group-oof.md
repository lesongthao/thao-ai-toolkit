# Chia Tập Chống Rò Rỉ: Purged Walk-Forward & Nested Group OOF

> Nguồn tham chiếu: [Scikit-learn Cross-Validation](https://scikit-learn.org/stable/modules/cross_validation.html) · [Advances in Financial ML — Purged CV](https://www.jmlr.org/papers/)

## 1. Bốn quy tắc chia tập không thỏa hiệp

1. **Dữ liệu có nhóm lặp lại (`clip_id`, `scene_group_id`, `user_id`):** Toàn bộ cửa sổ/mẫu phát sinh từ cùng một thực thể vật lý **chỉ được phép nằm trong duy nhất 1 fold**. Trong hệ đa giai đoạn (*Stage 1 Proposal → Stage 2 Classifier*), phải tách `GroupKFold` / `StratifiedGroupKFold` ngay từ vòng lặp ngoài (**Nested OOF**); tuyệt đối không gom dự đoán `in-sample` của Stage 1 để huấn luyện bộ lọc Stage 2.
2. **Dữ liệu chuỗi thời gian / sự kiện (`timestamp`, `cycle_seq`):** Bắt buộc dùng **Walk-Forward** (cửa sổ mở rộng *Expanding* hoặc trượt *Rolling*): mọi mẫu huấn luyện và bộ hiệu chuẩn đều phải có thời gian kết thúc nhỏ hơn thời gian bắt đầu của tập kiểm tra.
3. **Loại bỏ vùng chồng lấn (*Purging & Embargo*):** Nếu đặc trưng hoặc nhãn phụ thuộc vào cửa sổ tương lai $h$ giây/nhịp (ví dụ dự báo sự cố trong `15s` tới hoặc lấy trung bình trượt 5 bước), xóa khỏi tập train mọi mẫu có nhãn trùm lên mốc bắt đầu của tập test (*Purge*) và chừa thêm khoảng đệm *Embargo* ở biên chia.
4. **Cô lập phép biến đổi:** Mọi bước `StandardScaler`, `Imputer`, trích chọn đặc trưng (*Feature Selection*) và hiệu chuẩn ngưỡng (`Platt`) bắt buộc fit độc lập trên từng `outer_train` rồi `.transform()` sang `val/test`.

## 2. Sơ đồ đường ống Nested OOF + Walk-Forward sạch 0% rò rỉ

```text
[Dữ liệu thô có group_id & timestamp]
   │
   ├─► Lớp Ngoài (Group / Walk-Forward Split) ──► Tập Test giữ nguyên đóng băng (1 lượt cuối)
   │
   └─► Lớp Trong (Inner Group OOF trên Train)
         ├─► Fit Scaler + Stage 1 trên inner_train ──► Sinh OOF scores cho inner_val
         ├─► Fit Calibrator (Platt/Temperature) trên inner_val OOF (không leak!)
         └─► Quét ngưỡng (có ràng buộc max_fpr, xử lý đúng ties <= threshold)
```

## 3. Bẫy kỹ thuật thực chiến hay gặp
- **Ngưỡng `max_fpr` không khả thi hoặc bị hòa điểm (*Threshold Ties*):** Khi quét ngưỡng tối đa Recall dưới ràng buộc `FPR <= alpha`, không âm thầm bỏ qua ràng buộc `max_fpr` khi không có điểm nào đạt; phải trả cờ cảnh báo ràng buộc bất khả thi hoặc giữ ngưỡng chặt nhất bên trên toàn bộ cụm điểm hòa nhau.
- **Đặt tham số lọc trước khi chọn mẫu:** Với bài toán đa ngưỡng trên từng cụm ứng viên (`proposal_score >= p_min`), luôn cố định `person_confidence_min` và luật chọn mẫu đồng nhất giữa bước quét tham số Val (`val_sweep`) và bước chấm Test (`test_eval`).

```powershell
# Kiểm tra rò rỉ tự động trước khi chạy huấn luyện
python -X utf8 -B skills/super-quant-ml/scripts/ml_bundle_audit.py split --input data/manifest.csv --split-col split --group-col clip_id --time-col started_at
```
