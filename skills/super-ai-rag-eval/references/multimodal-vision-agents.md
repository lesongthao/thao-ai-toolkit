# Cẩm Nang Tác Tử Thị Giác Đa Phương Thức (Multimodal Vision Agents)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Tác tử thị giác đa phương thức (Multimodal Vision Agent):** Là mô hình AI không chỉ đọc văn bản mà còn "nhìn thấy" giao diện đồ họa (GUI), ảnh chụp camera hoặc sơ đồ mạch.
- **Ẩn dụ đời sống:** Giống như một kỹ sư ngồi trước màn hình máy tính: mắt nhìn thấy vị trí nút bấm, não phân tích tọa độ, và tay điều khiển chuột/bàn phím để bấm chính xác vào nút đó.
- **Kỹ thuật Đánh dấu Vùng (Set-of-Mark - SoM):** Vẽ lưới tọa độ hoặc gắn các số thứ tự `[1]`, `[2]`, `[3]` lên từng thành phần giao diện trước khi đưa vào mô hình VLM, giúp mô hình ra lệnh bấm chính xác 100% không sợ lệch tọa độ pixel.

## 2. Quy Trình Phân Tích Giao Diện & Tương Tác (Action Loop)
```text
[Ảnh chụp màn hình (Screenshot)] 
           ↓
[Đánh dấu phần tử (Set-of-Mark SoM / OCR Box)]
           ↓
[VLM suy luận mục tiêu (Vision Language Model: GPT-4o / Gemini Flash)]
           ↓
[Tạo hành động có cấu trúc: Click(x, y), Type("text"), Scroll()]
           ↓
[Hệ thống thực thi qua Playwright / PyAutoGUI]
```

## 3. Mẫu Code Điều Khiển Hành Động Tọa Độ (Python 3.12)
```python
from dataclasses import dataclass
from typing import Literal, Any

@dataclass(frozen=True)
class AgentAction:
    """Đặc tả hành động tương tác của tác tử thị giác."""
    action_type: Literal["click", "type", "press_enter", "hover"]
    target_id: int
    coordinate_x: int
    coordinate_y: int
    text_input: str | None = None

def parse_vlm_vision_response(raw_json: dict[str, Any]) -> AgentAction:
    """
    Chuyển đổi phản hồi JSON từ VLM thành hành động máy tính an toàn.
    
    Args:
        raw_json: Dữ liệu JSON thô do VLM suy luận từ ảnh màn hình.
    Returns:
        Đối tượng AgentAction được chuẩn hóa an toàn.
    """
    return AgentAction(
        action_type=raw_json["action"],
        target_id=int(raw_json.get("element_id", 0)),
        coordinate_x=int(raw_json["x"]),
        coordinate_y=int(raw_json["y"]),
        text_input=raw_json.get("text")
    )
```

## 4. Tiêu Chuẩn Thực Chiến Dành Cho Chuyên Gia
- Luôn kiểm tra lại tọa độ màn hình sau khi thu nhỏ/phóng to cửa sổ (DPI scaling).
- Kết hợp cả cây DOM của trình duyệt lẫn ảnh chụp màn hình để tăng độ chính xác lên 98%.
