# Cẩm Nang PyTorch Chuyên Sâu & Huấn Luyện Tăng Tốc AMP

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Độ chính xác hỗn hợp tự động (Automatic Mixed Precision - AMP):** Kỹ thuật kết hợp thông minh giữa định dạng dấu phẩy động 16-bit (FP16/BF16) cho các phép nhân ma trận song song siêu nhanh, và định dạng 32-bit (FP32) cho các bước cộng dồn trọng số để chống tràn số dưới (Underflow).
- **Ẩn dụ đời sống:** Giống như một công ty: các nhân viên thực thi làm việc với các con số xấp xỉ nhanh gọn để kịp tiến độ hàng ngày; phòng kế toán tài chính giữ sổ cái với độ chính xác đến từng đồng xu để không bao giờ bị thất thoát tiền bạc.
- **Hiện tượng nghẽn cổ chai bộ đọc (DataLoader Bottleneck):** Nếu việc đọc ảnh từ ổ đĩa và tiền xử lý CPU chạy quá chậm, các lõi GPU đắt tiền sẽ rơi vào trạng thái chờ nhàn rỗi (GPU Starvation).

## 2. Mã Nguồn Vòng Lặp Huấn Luyện Chuẩn Production Với AMP
```python
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

def train_one_epoch_amp(
    model: nn.Module,
    dataloader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
    scaler: torch.amp.GradScaler,
    device: str = "cuda"
) -> float:
    """Vòng lặp huấn luyện tối ưu tốc độ bằng PyTorch AMP và GradScaler."""
    model.train()
    total_loss = 0.0

    for inputs, targets in dataloader:
        inputs, targets = inputs.to(device, non_blocking=True), targets.to(device, non_blocking=True)
        optimizer.zero_grad(set_to_none=True) # Tiết kiệm bộ nhớ hơn so với zero_grad()

        # Thực thi lan truyền tiến (Forward Pass) với độ chính xác hỗn hợp
        with torch.amp.autocast(device_type="cuda", dtype=torch.float16):
            outputs = model(inputs)
            loss = criterion(outputs, targets)

        # Lan truyền ngược có vảy khuếch đại gradient (Backward Pass)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()

        total_loss += loss.item()

    return total_loss / len(dataloader)
```

## 3. Tiêu Chuẩn Cấu Hình DataLoader Không Nghẽn Cổ Chai
- Luôn bật cờ `pin_memory=True` khi nạp dữ liệu lên GPU để sử dụng bộ nhớ khóa trang (Page-locked Memory), giúp tốc độ sao chép qua bus PCIe đạt mức tối đa.
- Thiết lập số lượng tiến trình con nạp dữ liệu `num_workers = min(4, os.cpu_count())`.\n