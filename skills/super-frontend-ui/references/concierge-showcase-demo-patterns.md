# Mẫu Kiến Trúc AI Concierge Showcase & Demo Web UI Python Thuần

> Mức kiểm chứng: tài liệu tham khảo tổng hợp từ bản chạy thử VinWonders Nha Trang (FourAE Track C1), chưa kiểm định chéo trên mọi trình duyệt di động. Kiểm thử giao diện đích bằng `tk.py ui audit` trước khi phát hành.

> Nguồn tham chiếu: [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) · [MDN Web Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility)

---

## 1. Khi Nào Chọn `showcase-concierge` Thay Vì `stripe-editorial`

`stripe-editorial` tối ưu cho bảng điều khiển dữ liệu phẳng hoặc cổng quản trị B2B. Ngược lại, khi xây dựng **AI Concierge, Trợ lý Lập lịch, Demo Hackathon hoặc Web Sản phẩm Tiêu dùng**, người dùng cần cảm giác tin cậy ngay trong `3` giây đầu kèm luồng thao tác tham số trực quan.

| Thành phần | `stripe-editorial` | `showcase-concierge` |
| :--- | :--- | :--- |
| **Ngôn ngữ bề mặt** | Nền `#f8fafc`, thẻ phẳng viền `1px`, không hero ảnh | Hero toàn cảnh có scrim tối bảo vệ chữ trắng + Dock điều khiển neo âm `-72px` |
| **Tâm điểm thao tác** | Thanh công cụ đầu bảng và bảng số liệu | Bộ dựng tham số phân đoạn + ô prompt tự nhiên + 1 nút CTA màu nóng (`--accent`) |
| **Hiển thị kết quả AI** | Bảng dữ liệu hoặc luồng chat | Workspace 2 cột (`1.32fr \| 0.88fr`): Timeline theo bước + Phiếu tổng hợp + Nhật ký Trace thu gọn |
| **Độ sạch mã nguồn** | Tuân thủ `ui_slop_audit` `0` lỗi | Tuân thủ `ui_slop_audit` `0` lỗi (không `!important`, không `text-shadow rgba`, không glow neon) |

Cài nhanh bảng token gốc vào dự án qua CLI:

```powershell
python -X utf8 -B tools/tk.py ui install --preset showcase-concierge --dest web/tokens.css --apply
```

---

## 2. Sáu Mẫu Tương Tác Đắt Giá Cần Tái Sử Dụng

### 2.1 Hero Scrim Đa Lớp & Floating Concierge Dock

Đặt khối thiết lập chính `.ui-concierge-dock` chồng nhẹ lên ảnh Hero (`margin-top: -72px; z-index: 15`) và phủ lên ảnh một lớp `linear-gradient` ngang-dọc đủ đậm (`rgba(3, 24, 32, 0.94)` ở góc chứa chữ). Cách làm này tách hẳn vùng điều khiển khỏi phần giới thiệu mà không làm người dùng phải cuộn trang mới thấy ô nhập liệu.

- Giới hạn **đúng `1` nút CTA nổi bật** (`.ui-btn-cta`) trên toàn màn hình; toàn bộ nút phụ (`Làm mới`, `Sao chép`, `In A4`) giữ kiểu `.ui-btn` trung tính.
- Viền đỉnh dock dùng thanh gradient `4px` chuyển từ `--primary` sang `--gold` và `--accent` thay cho viền phát sáng xung quanh thẻ.

### 2.2 Bộ Nhập Liệu Tiếng Việt Thông Minh & Đồng Bộ 2 Chiều An Toàn

Khi người dùng nhập số tiền hoặc thông số kiểu tiếng Việt tự nhiên (`"3tr5"`, `"3 triệu rưỡi"`, `"3500k"`), giao diện nên chuẩn hóa mượt mà mà không làm giật con trỏ:

```javascript
function parseSmartBudget(raw) {
  const s = String(raw ?? "").trim().toLowerCase();
  if (!s) return 0;
  const mHalf = s.match(/^(\d+)\s*(?:tr|triệu|trieu)\s*rưỡi$/);
  if (mHalf) return Number(mHalf[1]) * 1000000 + 500000;
  const mTrDec = s.match(/^(\d+(?:[.,]\d+)?)\s*(?:tr|triệu|trieu|t)$/);
  if (mTrDec) return Math.round(Number(mTrDec[1].replace(",", ".")) * 1000000);
  const digits = s.replace(/[^\d]/g, "");
  return digits ? Number(digits) : 0;
}
```

- **Giữ vị trí con trỏ (`selectionStart`):** Đếm số chữ số đứng trước con trỏ trước khi chèn dấu phân cách nghìn, rồi đặt lại `setSelectionRange(pos, pos)` sau khi định dạng.
- **Cờ `promptAutoSynced`:** Khi người dùng chỉnh thanh tham số phía trên, đồng bộ lại ô prompt nếu họ chưa tự sửa tay; ngay khi phát hiện sự kiện `input` trong `<textarea>`, tắt `promptAutoSynced = false` để không ghi đè câu chữ người dùng đang gõ.
- **Lưới Preset 2x4 tách bạch kịch bản:** Hàng 1 chứa `4` kịch bản chuẩn (*Happy Path*), hàng 2 chứa `4` tình huống biên/từ chối an toàn (*Thiếu dữ liệu*, *Ngân sách không đủ*, *Hỏi giá chưa niêm yết*, *Ép vượt rào an toàn*) để khách hàng và người chấm thử được toàn bộ ranh giới sản phẩm chỉ bằng 1 chạm.

### 2.3 Popover Danh Mục Chống Rung Trên Desktop & Đóng Chủ Động Trên Mobile

Trên lưới thẻ danh mục, đặt nút mở popover ngay góc ảnh kết hợp độ trễ đóng `110ms` (`setTimeout`) khi rê chuột từ nút sang khung danh sách để không bị nháy tắt giữa khe hở `8px`. Trên màn hình nhỏ (`<= 768px`), hiện nút đóng `×` rõ ràng bên trong tiêu đề popover cùng sự kiện bấm ra ngoài để đóng.

### 2.4 Progressive Disclosure Cho Kết Quả AI & Bộ Lọc Văn Bản Đích

Câu trả lời thô từ LLM hoặc công cụ backend thường chứa mã định danh kỹ thuật (`[A08]`, `(synthetic)`, dấu nối `·`). Hãy tách rõ `2` lớp hiển thị:

1. **Lớp khách hàng cuối:** Chạy bộ lọc `humanizeUiText()` trước khi dựng timeline hoặc sao chép ra clipboard, biến mã kỹ thuật thành tên tiếng Việt tự nhiên; hiển thị đủ `6` trạng thái (`Empty` có nút quay lại thiết lập, `Skeleton Shimmer`, `Populated Timeline`, `Ask More`, `Blocked`, `Actionable Error` có nút thử lại).
2. **Lớp kỹ thuật thu gọn (`<details>`):** Gom `models`, `model_calls`, `tool_calls`, `tokens_in`, `tokens_out`, `elapsed_s` và bảng từng bước vào thẻ `<details>` ở cuối cột phải để giữ giao diện sạch sẽ nhưng vẫn kiểm tra được bằng chứng token ngay khi cần.

### 2.5 Bản Đồ / Sơ Đồ SVG Tương Tác Đồng Bộ 2 Chiều

Vẽ tuyến đường cong Bezier (`<path d="M... Q... ...">`) và các điểm dừng (`<g class="zone-node" tabindex="0" role="button">`) chồng trực tiếp lên ảnh nền bằng SVG `viewBox` cố định. Gắn lắng nghe đồng bộ `mouseenter`, `click`, `Enter` và `Space` giữa từng thẻ dừng bên cột Timeline trái và từng nút trên bản đồ SVG bên phải.

### 2.6 Phiếu Tổng Hợp Boarding-Pass & Hỗ Trợ In A4 (`@media print`)

Khối chi phí bên cột phải dùng phần đầu màu tối (`--primary-deep`) chứa 1 con số tổng lớn (`tabular-nums`), phần thân liệt kê dòng chi phí bằng lưới 2 cột phẳng và 2 nút tiện ích (`Sao chép`, `In / Lưu PDF`). Khi in, `@media print` ẩn `.ui-no-print` (topbar, hero, dock điều khiển, footer, trace) để xuất đúng trang kết quả gọn trên giấy A4.

---

## 3. Mẫu Máy Chủ Python Stdlib Không Phụ Thuộc Ngoài

Dùng cho demo AI cục bộ cần `0` bước build Node/Vite mà vẫn an toàn luồng và chống lỗi chiếm cổng trên Windows:

```python
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

_TRACE_LOCK = threading.Lock()


class StrictThreadingHTTPServer(ThreadingHTTPServer):
    """Không cho phép bind đè lên cổng đang có tiến trình khác lắng nghe trên Windows."""

    allow_reuse_address = False


def create_server(host: str = "127.0.0.1", port: int = 8765, handler_cls: type[BaseHTTPRequestHandler] = BaseHTTPRequestHandler) -> ThreadingHTTPServer:
    """Khởi tạo máy chủ cục bộ; tự chuyển sang cổng rảnh bất kỳ khi cổng mặc định bận."""
    try:
        return StrictThreadingHTTPServer((host, port), handler_cls)
    except OSError:
        if port != 0:
            return StrictThreadingHTTPServer((host, 0), handler_cls)
        raise


def resolve_safe_asset(assets_dir: Path, raw_name: str, allowed_mimes: dict[str, str]) -> tuple[Path, str] | None:
    """Chặn Path Traversal và chỉ cho phép đọc tệp tĩnh nằm trực tiếp trong thư mục assets."""
    if not raw_name or "/" in raw_name or "\\" in raw_name or ".." in raw_name:
        return None
    target = (assets_dir / raw_name).resolve()
    mime = allowed_mimes.get(target.suffix.lower())
    if not mime or target.parent != assets_dir.resolve() or not target.is_file():
        return None
    return target, mime
```
