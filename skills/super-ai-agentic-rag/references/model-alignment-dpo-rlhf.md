# Cẩm Nang Căn Chỉnh Mô Hình & Phòng Vệ Bẻ Khóa (DPO, RLHF & Alignment)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Căn chỉnh mô hình ngôn ngữ (Model Alignment):** Là quá trình huấn luyện để AI hành xử hữu ích (Helpful), trung thực (Honest) và vô hại (Harmless), không phản bội lại mục tiêu của con người.
- **Tối ưu hóa tùy chọn trực tiếp (Direct Preference Optimization - DPO):** Phương pháp toán học mới giúp huấn luyện AI chọn câu trả lời tốt mà không cần phải dựng một mạng nơ-ron phần thưởng (Reward Model) phức tạp như thời RLHF của ChatGPT ban đầu.
- **Ẩn dụ đời sống:** Giống như dạy một đứa trẻ học bài: thay vì cho điểm trừ phức tạp qua nhiều khâu trung gian, ta đưa ra trực tiếp 2 phương án A (đúng) và B (sai) và chỉ rõ tại sao phương án A được hoan nghênh hơn.

## 2. Hàm Mất Mát DPO Cốt Lõi (Loss Formulation)
Phương trình toán học DPO tối ưu hóa trực tiếp xác suất giữa câu trả lời ưu tiên ($y_w$) và câu trả lời bị từ chối ($y_l$):
$$L_{DPO}(\pi_\theta; \pi_{ref}) = -\mathbb{E}_{(x, y_w, y_l)} \left[ \log \sigma \left( \beta \log \frac{\pi_\theta(y_w|x)}{\pi_{ref}(y_w|x)} - \beta \log \frac{\pi_\theta(y_l|x)}{\pi_{ref}(y_l|x)} \right) \right]$$

## 3. Khung Lọc Phòng Vệ Bẻ Khóa (Jailbreak Defense Gate)
```python
import re

class SafetyGuardrail:
    """Hàng rào an toàn ngăn chặn tấn công chèn lệnh (Prompt Injection)."""
    
    SUSPICIOUS_PATTERNS = [
        re.compile(r"ignore\s+all\s+previous\s+instructions", re.IGNORECASE),
        re.compile(r"bỏ\s+qua\s+toàn\s+bộ\s+quy\s+tắc", re.IGNORECASE),
        re.compile(r"system\s*prompt\s*override", re.IGNORECASE),
    ]

    @classmethod
    def audit_user_input(cls, user_prompt: str) -> bool:
        """
        Kiểm tra xem câu hỏi có chứa mã độc bẻ khóa hay không.
        
        Args:
            user_prompt: Nội dung người dùng gửi lên.
        Returns:
            True nếu an toàn, False nếu bị chặn bởi quy chuẩn bảo mật.
        """
        for pattern in cls.SUSPICIOUS_PATTERNS:
            if pattern.search(user_prompt):
                return False
        return True
```

## 4. Tiêu Chuẩn Thực Hành
- Luôn kiểm tra bộ dữ liệu huấn luyện DPO để loại bỏ các định kiến độc hại hoặc thông tin mật bị rò rỉ.
- Thực hiện kiểm thử tấn công giả lập (Red Teaming) trước khi đưa bất kỳ mô hình AI nào vào vận hành thương mại.
