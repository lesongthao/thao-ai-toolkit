# Mẫu Giao Diện Ứng Dụng AI, Agentic RAG, Trích Dẫn Nguồn & Bảng Chấm Điểm Eval

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [shadcn/ui](https://github.com/shadcn-ui/ui/tree/968d8cb9dc42ae5d52e8fd356cf84596ec832a26) · [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937)

---

## 1. Bố Cục 3 Cột Chuẩn Mực Cho Không Gian Làm Việc AI & RAG (*Evidence-First AI UI*)

Khác với khung chat giải trí đơn thuần, ứng dụng AI phục vụ kỹ thuật, tài chính và doanh nghiệp phải đặt **Bằng chứng xác thực (*Provenance*)** ngang hàng với câu trả lời:

```text
┌──────────────────┬───────────────────────────────────────┬──────────────────────────┐
│ Lịch sử & Bộ lọc │ Không gian Hội thoại & Tác tử (60%)   │ Ngăn Bằng chứng Nguồn    │
│ (220px)          │                                       │ (Citation Drawer - 35%)  │
│ - Phiên làm việc │ [Câu hỏi người dùng]                  │ 📄 PRD_v1.1.md (Mục 3.2) │
│ - Chọn kho tài   │ [▾ Đã gọi 2 công cụ · 410ms · 680 tk] │ Điểm tương đồng: 0.89    │
│   liệu tra cứu   │ Câu trả lời có gắn thẻ số [1], [2]... │ > Đoạn trích nguyên văn  │
│ - Ngưỡng độ tin  │ [Sao chép] [Báo sai lệch] [Thử lại]   │   được tô sáng vàng nhạt │
└──────────────────┴───────────────────────────────────────┴──────────────────────────┘
```

---

## 2. Bốn Quy Tắc Vàng Khi Hiển Thị Luồng Sinh Chữ & Công Cụ Của Tác Tử (*Agent UX*)

1. **Chống giật cuộn khi chữ đang chảy (*Smart Auto-Scroll Lock*):**
   Khi câu trả lời đang chảy từng cụm từ (*Streaming*), chỉ tự động cuộn xuống đáy nếu người dùng đang đứng ở vùng đáy (`distanceFromBottom < 60px`). Hễ người dùng chủ động lăn chuột lên trên để đọc đoạn đầu, **phải dừng ép cuộn ngay lập tức** và hiện nút nhỏ *"↓ Xuống cuối câu trả lời"*.
2. **Hộp Suy luận & Gọi công cụ thu gọn gọn gàng (*Collapsible Tool-Call Trace*):**
   Không đổ tràn hàng trăm dòng JSON thô của công cụ ra giữa luồng đọc. Gom gọn vào một thanh trạng thái mảnh (`<details>`):
   - Khi đang chạy: `[Đang tra cứu kho Vector 'quy-dinh-hoan-tien'…]`
   - Khi hoàn tất: `[✓ Đã tra cứu 4 đoạn tài liệu & kiểm tra tỷ giá · 380 ms]` — bấm vào mới mở xem tham số đầu vào/đầu ra chi tiết.
3. **Thẻ trích dẫn nguồn bấm được (*Interactive Citation Badges*):**
   Mỗi con số hoặc khẳng định quan trọng gắn huy hiệu nhỏ `className="inline-flex items-center px-1.5 py-0.5 text-xs font-mono font-semibold rounded bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100"`. Bấm vào `[1]` sẽ mở *Ngăn Bằng chứng* bên phải, cuộn tới đúng đoạn văn bản gốc và tô nền vàng nhạt (`bg-amber-100/70`) để người dùng kiểm chứng thật-giả trong 2 giây.
4. **Cảnh báo Độ tin cậy thấp (*Abstention & Low-Confidence Banner*):**
   Khi điểm truy xuất thấp dưới ngưỡng và hệ thống từ chối đoán mò, hiển thị hộp thông báo trung tính màu vàng Amber nêu rõ: *"Không tìm thấy quy định khớp trong tài liệu hiện hành — Dưới đây là 2 đoạn gần nhất để anh/chị tự đối chiếu"*.

---

## 3. Thiết Kế Bảng Điều Khiển Đánh Giá Mô Hình (*Eval Scorecard & Failure Explorer*)

Dành cho giao diện xem báo cáo đánh giá AI (`eval_card`, đối chiếu `Baseline v1` vs `Candidate v2`):

- **Thẻ Tóm tắt Cổng Kiểm Định (*Gate Verdict Banner*):** Thanh đầu trang hiển thị rõ trạng thái `CỔNG PHÁT HÀNH: ĐẠT (PASS)` hoặc `BỊ CHẶN (BLOCKED)` kèm lý do chặn cụ thể (ví dụ: *"Lát cắt `prompt_injection` giảm 4.0%, vi phạm ngưỡng chống tụt lùi"*).
- **Bảng Điểm Có Khoảng Tin Cậy (`tabular-nums`):** Luôn hiển thị kèm cỡ mẫu `n`, chênh lệch `+Delta%` và khoảng tin cậy `95% CI` thay vì chỉ vẽ biểu đồ tròn màu mè vô nghĩa.
- **Bộ lọc Ca lỗi Đối kháng (*Side-by-Side Diff Explorer*):** Cho phép lọc nhanh `Chỉ hiện ca V1 sai -> V2 đúng (Cải thiện)` và `Ca V1 đúng -> V2 sai (Tụt lùi / Regression)`, đặt câu trả lời của 2 phiên bản nằm cạnh nhau kèm lời giải thích của bộ chấm điểm.
