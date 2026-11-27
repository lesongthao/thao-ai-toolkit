# Cẩm Nang Kiến Trúc AI Thế Hệ Mới: Mamba SSM & Hỗn Hợp MoE

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Mô hình không gian trạng thái chọn lọc (Mamba State Space Model - SSM):** Kiến trúc đột phá thay thế cơ chế Attention của Transformer, cho phép mô hình AI xử lý các chuỗi văn bản hoặc luồng telemetry dài hàng triệu tokens với độ phức tạp tính toán tuyến tính $O(N)$ thay vì bậc hai $O(N^2)$.
- **Hỗn hợp các chuyên gia (Mixture of Experts - MoE):** Thay vì kích hoạt toàn bộ mạng nơ-ron cho mỗi từ (rất tốn điện và chậm), MoE chia mạng thành nhiều "chuyên gia" nhỏ và dùng một mạng định tuyến (Router Gate) chỉ đánh thức 2 chuyên gia giỏi nhất cho câu hỏi đó.
- **Ẩn dụ đời sống:** Transformer giống như một hội đồng 100 giáo sư cùng nghe và thảo luận từng từ bạn nói (rất sâu sắc nhưng tốn thời gian); MoE giống như lễ tân bệnh viện: bạn đau răng thì chỉ dẫn bạn vào gặp bác sĩ nha khoa, không làm phiền 99 bác sĩ còn lại!

## 2. So Sánh Độ Phức Tạp Xử Lý Ngữ Cảnh Siêu Dài
```text
Độ phức tạp tính toán & Bộ nhớ:
- Transformer (Attention): O(N²) -> Chuỗi dài 100.000 tokens là tràn sạch bộ nhớ VRAM!
- Mamba SSM (Linear State): O(N)  -> Chuỗi dài 1.000.000 tokens chạy êm ru và mượt mà!
```

## 3. Kiến Trúc Mạng Định Tuyến Trong Lớp MoE (Python PyTorch)
```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class SimpleMoELayer(nn.Module):
    """Lớp mạng Hỗn hợp chuyên gia MoE chọn lọc Top-2 chuyên gia tối ưu."""
    def __init__(self, d_model: int, num_experts: int = 8, top_k: int = 2):
        super().__init__()
        self.num_experts = num_experts
        self.top_k = top_k
        self.router = nn.Linear(d_model, num_experts)
        # Khởi tạo danh sách các mạng chuyên gia FeedForward
        self.experts = nn.ModuleList([
            nn.Sequential(nn.Linear(d_model, d_model * 4), nn.SiLU(), nn.Linear(d_model * 4, d_model))
            for _ in range(num_experts)
        ])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x có kích thước (batch_size, seq_len, d_model)
        logits = self.router(x)
        weights, indices = torch.topk(F.softmax(logits, dim=-1), self.top_k)
        
        output = torch.zeros_like(x)
        for i in range(self.top_k):
            expert_idx = indices[..., i]
            expert_weight = weights[..., i].unsqueeze(-1)
            # Tính toán phân tán qua chuyên gia được chọn
            for e_id in range(self.num_experts):
                mask = (expert_idx == e_id)
                if mask.any():
                    expert_fn = self.experts[e_id]
                    expert_out = expert_fn(x[mask])
                    output[mask] += expert_weight[mask] * expert_out
        return output
```

## 4. Tiêu Chuẩn Ứng Dụng Trong Tác Tử Tương Lai
- Ứng dụng Mamba SSM cho các bài toán phân tích chuỗi thời gian dài vô tận như nhật ký CAN Bus xe điện liên tục nhiều ngày.
- Tận dụng MoE để chạy mô hình ngôn ngữ lớn mạnh mẽ trên các máy chủ biên với mức tiêu thụ tài nguyên tối thiểu.\n
