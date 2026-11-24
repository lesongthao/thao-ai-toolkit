# Cẩm Nang Hàm Mất Mát Nâng Cao & Lịch Điều Chỉnh Tốc Độ Học

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Hàm mất mát tiêu điểm (Focal Loss):** Được thiết kế để giải quyết bài toán mất cân bằng dữ liệu cực đoan (Class Imbalance - ví dụ xe đỗ vi phạm chỉ chiếm 1%, xe bình thường chiếm 99%). Hàm tự động giảm mức phạt đối với các mẫu dữ liệu dễ nhận diện, buộc mô hình phải dồn toàn bộ sự tập trung vào các mẫu khó.
- **Ẩn dụ đời sống:** Giống như một thầy giáo kèm học sinh: những bài toán cộng trừ đơn giản học sinh đã làm đúng 100 lần thì không cần chấm điểm khen ngợi nữa; thầy giáo dành toàn bộ thời gian uốn nắn và sửa bài cho những bài toán đố hóc búa mà học sinh hay làm sai.
- **Lịch hạ tốc độ học hình Cosine (Cosine Annealing LR):** Giảm tốc độ học một cách êm ái theo đồ thị hình sóng Cosine, kết hợp giai đoạn khởi động nhẹ (Warmup) giúp mô hình tránh bị nổ gradient ở những vòng lặp đầu tiên.

## 2. Công Thức & Triển Khai Toán Học Của Focal Loss
Hàm mất mát Focal Loss chuẩn hóa với tham số tập trung $\gamma$:
$$FL(p_t) = -lpha_t (1 - p_t)^\gamma \log(p_t)$$

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class BinaryFocalLoss(nn.Module):
    """Hàm mất mát Focal Loss xử lý dữ liệu mất cân bằng nhãn nhị phân."""
    def __init__(self, alpha: float = 0.25, gamma: float = 2.0):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma

    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        bce_loss = F.binary_cross_entropy_with_logits(logits, targets, reduction="none")
        probs = torch.sigmoid(logits)
        p_t = probs * targets + (1.0 - probs) * (1.0 - targets)
        focal_weight = self.alpha * (1.0 - p_t) ** self.gamma
        return torch.mean(focal_weight * bce_loss)
```

## 3. Tiêu Chuẩn Thực Hành Huấn Luyện Mô Hình
- Luôn khởi động với tốc độ học nhỏ (Learning Rate Warmup từ 3 đến 5 epochs) trước khi tăng lên đỉnh cực đại để ổn định các lớp chuẩn hóa (BatchNorm / LayerNorm).
- Áp dụng kỹ thuật cắt cụt đạo hàm (Gradient Clipping `torch.nn.utils.clip_grad_norm_`) với ngưỡng `max_norm=1.0` để chống hiện tượng nổ gradient.\n