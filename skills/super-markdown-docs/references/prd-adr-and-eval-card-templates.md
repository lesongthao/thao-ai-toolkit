# Khung Đặc Tả PRD, Quyết Định Kiến Trúc (ADR) & Báo Cáo Thực Nghiệm AI (Eval Card)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Anthropic doc-coauthoring](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/doc-coauthoring) · [Diátaxis Framework](https://diataxis.fr/)

---

## 1. Khung `PRD.md` Chuẩn Kỹ Sư Thực Chiến (Không Viết Văn Xuôi Mơ Hồ)

Mọi yêu cầu trong `PRD.md` (*Product Requirements Document — Tài liệu đặc tả yêu cầu sản phẩm*) đều phải **kiểm thử được bằng phép đo nhị phân Đạt/Trượt**:

```markdown
# PRD — [Tên Hệ Thống] (Phiên bản 1.0)

## 1. Bài Toán & Bối Cảnh Vận Hành
- **Hiện trạng & Điểm nghẽn:** Nêu rõ lỗi hoặc chi phí đang gặp (kèm tần suất/con số).
- **Đối tượng vận hành trực tiếp:** Kỹ thuật viên trạm sạc / Nhân viên vận hành / Người dùng cuối.

## 2. Mục Tiêu Định Lượng & Phạm Vi Loại Trừ (Goals & Non-Goals)
| Mã mục tiêu | Chỉ số đo lường (Metric) | Ngưỡng nghiệm thu (Target) | Phương pháp đo |
| :--- | :--- | :--- | :--- |
| `G-01` | Độ trễ phản hồi API `P95` | `<= 300 ms` | Kiểm thử tải 50 kết nối đồng thời |
| `G-02` | Tỷ lệ trích xuất đúng hóa đơn | `>= 92.0%` trên tập kiểm thử 100 mẫu | Bộ chấm tự động `pytest` |

- **Phạm vi loại trừ (Non-Goals):** Liệt kê rõ những gì *không* làm ở phiên bản này để khóa phạm vi dự án.

## 3. Yêu Cầu Chức Năng & Xử Lý Biên (Functional & Edge-Case Specs)
- Mỗi chức năng ghi rõ: **Đầu vào hợp lệ**, **Đầu ra kỳ vọng**, và **Hành vi khi gặp lỗi/mất mạng/rỗng**.

## 4. Ràng Buộc Hệ Thống & Bảo Mật
- Ngân sách bộ nhớ / phần cứng (ví dụ: SRAM ESP32 còn trống `>= 80 KB`, điện áp chân ADC `<= 3.3V`).
- Quy định quản lý khóa bí mật qua `.env` và nhật ký ẩn thông tin nhạy cảm (*PII Redaction*).
```

---

## 2. Bản Ghi Quyết Định Kiến Trúc (`ADR` — Architecture Decision Record)

Khi chọn một công nghệ quan trọng (ví dụ: chọn `SQLite WAL` thay vì `PostgreSQL` cho thiết bị biên, hay chọn `CBOR` thay vì `JSON` qua sóng LoRaWAN), hãy ghi lại bảng đánh đổi ngắn gọn trong `docs/ARCHITECTURE.md`:

```markdown
### ADR-001: Chọn SQLite chế độ WAL cho hàng đợi sự kiện tại biên (Edge Queue)
- **Trạng thái:** Đã chấp thuận (2026-11-18)
- **Bối cảnh:** Thiết bị biên Jetson/PC công nghiệp cần lưu đệm 10.000 sự kiện khi đứt cáp quang mà không tốn RAM chạy dịch vụ cơ sở dữ liệu rời.
- **Các phương án cân nhắc:**
  1. *Tệp JSON nối đuôi:* Dễ hỏng tệp khi mất điện đột ngột, không có khóa giao dịch.
  2. *SQLite chế độ WAL (Được chọn):* Đảm bảo toàn vẹn giao dịch ACID, đọc-ghi đồng thời mượt, có sẵn trong thư viện chuẩn Python.
  3. *PostgreSQL Docker:* Quá nặng cho thiết bị biên RAM 4GB.
- **Hệ quả & Ràng buộc:** Bắt buộc bật `PRAGMA journal_mode=WAL;` và `PRAGMA busy_timeout=5000;` ngay khi mở kết nối.
```

---

## 3. Khung Báo Cáo Đánh Giá Hệ Thống AI (`eval_card.md` / `model_card.md`)

Dành cho các bài Lab đánh giá AI, RAG và Thị giác máy tính — trình bày trung thực như một công bố kỹ thuật nghiêm túc:

1. **Định danh Hệ thống & Bộ dữ liệu (*System & Dataset Provenance*):** Phiên bản mã nguồn (mã băm Git SHA), kích thước tập mẫu `N`, phân bố từng lát cắt (*Slices*: ca dễ, ca nhiễu, ca gài bẫy *Prompt Injection*, ca từ chối trả lời).
2. **Hiệu chuẩn Giám khảo (*Judge Calibration* — nếu dùng LLM-as-a-Judge):** Chỉ số đồng thuận `Cohen's Kappa`, độ nhạy `TPR`, độ đặc hiệu `TNR` và ước lượng đã hiệu chỉnh sai số *Rogan–Gladen* kèm khoảng tin cậy `95% CI`.
3. **Bảng Kết quả Đối chiếu Phiên bản (*Baseline vs Candidate Matrix*):**

| Lát cắt đánh giá (Slice) | Số mẫu (`n`) | Bản gốc (`v1`) | Bản nâng cấp (`v2`) | Độ lệch (`Delta`) | Khoảng tin cậy `95% CI` | Kết luận cổng CI |
| :--- | ---: | ---: | ---: | ---: | :---: | :---: |
| Toàn tập (*Overall*) | 120 | 74.2% | **89.2%** | `+15.0%` | `[+8.4%, +21.5%]` | ĐẠT |
| Nhóm gài bẫy bảo mật | 25 | 60.0% | **96.0%** | `+36.0%` | `[+18.0%, +52.0%]` | ĐẠT |

4. **Phân loại Lỗi Căn nguyên (*Failure Taxonomy*) & Giới hạn Tồn đọng:** Gom lỗi theo tầng hệ thống (tầng truy xuất dữ liệu, tầng suy luận công cụ, tầng định dạng đầu ra), trích dẫn mã ca lỗi cụ thể (`case_id`) và nêu rõ rủi ro còn lại khi vận hành thực tế.
