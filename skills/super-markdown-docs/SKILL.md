---
name: super-markdown-docs
description: "Thiết kế tài liệu kỹ thuật Markdown chuẩn kỹ sư trưởng: kiến trúc Diátaxis, README sản phẩm, PRD/ADR/Eval Card, sơ đồ Mermaid C4/Sequence/State không lỗi cú pháp, bảng thông số phần cứng/API, KaTeX và văn phong Chấp Bút Vô Hình (Zero AI Footprint)."
---

# Kiến trúc Tài liệu Kỹ thuật & Sơ đồ Markdown (`super-markdown-docs`)

Áp dụng kỹ năng này cho mọi tệp `.md` xuyên suốt dự án (`README.md`, `PRD.md`, `ARCHITECTURE.md`, `ADR`, `eval_card.md`, báo cáo nghiệm thu Lab/Đồ án) để đạt độ sắc nét cấp sản phẩm thương mại và học thuật cao cấp.

## Quy trình đồng sáng tạo 4 bước (4-Stage Authoring Loop)

1. **Định vị mục đích theo khung Diátaxis (trước khi đặt bút):** Xác định rõ tài liệu thuộc góc nào trong 4 góc (*Tutorial* cầm tay chỉ việc, *How-To* giải quyết tác vụ, *Reference* tra cứu thông số/API, hay *Explanation* giải thích kiến trúc & đánh đổi). Không trộn lẫn cả 4 kiểu vào một trang hỗn độn.
2. **Thiết kế khung xương & bảng định lượng:** Lập dàn ý tiêu đề phân cấp chặt (`H1 -> H2 -> H3`, không nhảy cấp). Chuyển các đoạn văn liệt kê dài dòng thành bảng thông số có đơn vị đo (`ms`, `V`, `mA`, `MB`, `% CI`), mã lỗi hoặc ma trận đánh đổi phương án.
3. **Trực quan hóa bằng sơ đồ Mermaid & GFM chuẩn cú pháp:** Mỗi tài liệu kiến trúc hoặc quy trình phức tạp phải có ít nhất 1 sơ đồ `mermaid` (`<= 15 nút/sơ đồ`), toàn bộ nhãn chứa dấu ngoặc/ký tự đặc biệt bắt buộc bọc trong dấu ngoặc kép (`id["Khối xử lý (v2)"]`).
4. **Khử dấu vết AI & Kiểm định tự động:** Loại bỏ hoàn toàn văn phong sáo rỗng, rào đón giả định hoặc lạm dụng biểu tượng cảm xúc đầu dòng; sau đó chạy công cụ kiểm tra tự động trước khi bàn giao:

```powershell
python -X utf8 -B skills/super-markdown-docs/scripts/md_quality_check.py --root <duong_dan_du_an>
```

## Bản đồ tài liệu chuyên sâu theo tác vụ

- **Thiết kế `README.md` cấp sản phẩm & phân tầng Diátaxis:** Đọc [Kiến trúc Diátaxis & Mẫu README Đa Lĩnh Vực](references/diataxis-and-readme-architecture.md).
- **Viết `PRD.md`, Quyết định Kiến trúc (`ADR`), `Eval Card` & Báo cáo Nghiệm thu:** Đọc [Khung Đặc Tả PRD, ADR & Báo Cáo Thực Nghiệm AI](references/prd-adr-and-eval-card-templates.md).
- **Vẽ sơ đồ Mermaid (C4, Sequence, State Machine RTOS/Agent, ERD) 0 lỗi GitHub:** Đọc [Quy Chuẩn Sơ Đồ Mermaid Kiến Trúc & Phần Cứng](references/mermaid-c4-and-hardware-diagrams.md).
- **Trình bày GitHub Alerts, Toán học KaTeX & Bảng chân GPIO/Register/API:** Đọc [Kỹ Thuật GFM Alerts, KaTeX & Bảng Thông Số Kỹ Thuật](references/gfm-katex-tables-and-hardware-specs.md).
- **Biên tập văn phong kỹ sư thực chiến không mùi AI:** Đọc [Quy Chuẩn Chấp Bút Vô Hình (Zero AI Footprint)](references/zero-ai-footprint-engineering-prose.md).
- **Công cụ quét lỗi cú pháp Markdown & Mermaid tự động:** Chạy `scripts/md_quality_check.py`.
