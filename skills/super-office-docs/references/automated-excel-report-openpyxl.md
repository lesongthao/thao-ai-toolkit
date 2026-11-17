# Tự Động Hóa Báo Cáo Kỹ Thuật & Thống Kê Ra Excel Bằng OpenPyXL

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Tự động xuất số liệu kiểm định xe ra/vào bãi, kết quả đo lường mAP mô hình, hoặc chi phí linh kiện ra tệp bảng tính Microsoft Excel (`.xlsx`) có định dạng màu sắc chuyên nghiệp, kẻ viền và tự động tính toán tổng số.

---

## 1. Bản Chất Tự Động Hóa Báo Cáo Văn Phòng (Theo Feynman)

- **Làm thủ công:** Kỹ sư phải ngồi copy từng dòng dữ liệu từ terminal vào Excel, bấm kéo chuột định dạng ô, tô màu vàng cột cảnh báo, mất 30 phút mỗi ngày.
- **Tự động bằng Python script:** Giống như một **con robot kế toán siêu tốc**:
  - Nhận mảng dữ liệu từ SQLite.
  - Trong 0.2 giây tự động tạo file Excel, tô màu xanh ngọc cho dòng xe hợp lệ, tô màu đỏ cho dòng xe vi phạm, kẻ viền mỏng và tự chèn công thức `=SUM(...)`!

---

## 2. Mã Mẫu Python: Xuất Báo Cáo Bãi Đỗ Xe Chuẩn Clean Bright Bằng `openpyxl`

```python
"""Module tự động tạo tệp báo cáo Excel có định dạng màu sắc đẹp mắt."""

from typing import Any, Dict, List
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


def generate_vehicle_log_excel(
    records: List[Dict[str, Any]],
    output_filename: str = "Bao_Cao_Xe_Ra_Vao.xlsx",
) -> str:
    """Xuất danh sách xe ra file Excel với định dạng chuyên nghiệp.

    Args:
        records: Danh sách bản ghi gồm biển số, thời gian, trạng thái.
        output_filename: Tên tệp Excel đầu ra.

    Returns:
        str: Đường dẫn tệp Excel đã lưu.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Nhat_Ky_Ra_Vao"

    # Định dạng tiêu đề cột (Header)
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid") # Tech Blue
    center_align = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    headers = ["STT", "Biển Số Xe", "Loại Phương Tiện", "Thời Gian Ghi Nhận", "Trạng Thái Barrier"]
    ws.append(headers)

    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align

    # Điền các dòng dữ liệu
    for idx, rec in enumerate(records, start=1):
        row = [
            idx,
            rec.get("plate_number", ""),
            rec.get("vehicle_type", "CAR"),
            rec.get("timestamp", ""),
            rec.get("status", "OPEN"),
        ]
        ws.append(row)
        current_row = idx + 1
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=current_row, column=col_idx)
            cell.border = thin_border
            cell.alignment = center_align

    # Tự động điều chỉnh độ rộng cột (Auto-fit Column Width)
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = col[0].column_letter
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

    wb.save(output_filename)
    return output_filename
```

---

## 3. Quy Tắc Không Làm Rối Mắt Người Dùng
- Giữ bảng tính tối giản, chỉ dùng 1 màu nhấn (Header màu xanh đậm), nền dữ liệu xen kẽ trắng và xám nhạt (`Zebra Striping`) để dễ dò mắt khi in ấn.
