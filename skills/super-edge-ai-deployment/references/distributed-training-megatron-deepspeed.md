# Cẩm Nang Huấn Luyện Phân Tán Mô Hình Lớn (Megatron & DeepSpeed)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Huấn luyện phân tán (Distributed Training):** Chia sẻ khối lượng tính toán khổng lồ của mô hình AI hàng chục tỷ tham số ra hàng trăm card đồ họa GPU liên kết qua mạng tốc độ cao (InfiniBand / RoCE).
- **Ẩn dụ đời sống:** Một cuốn bách khoa toàn thư nặng 100kg không thể nhét vừa vào ba lô của một người (tràn bộ nhớ VRAM). Ta phải xé cuốn sách thành nhiều tập nhỏ, giao cho 8 người mang vác cùng lúc và đồng bộ thông tin qua bộ đàm.
- **Kỹ thuật DeepSpeed ZeRO (Zero Redundancy Optimizer):** Triệt tiêu hoàn toàn sự dư thừa bộ nhớ giữa các GPU:
  - **ZeRO-1:** Phân mảnh trạng thái bộ tối ưu (Optimizer States) chia đều cho các GPU.
  - **ZeRO-2:** Phân mảnh tiếp đạo hàm suy biến (Gradients).
  - **ZeRO-3:** Phân mảnh toàn bộ các tham số trọng số mô hình (Model Parameters), cho phép chạy mô hình 70B trên cụm GPU tầm trung.

## 2. Các Dạng Song Song Hóa Trong Megatron-LM
1. **Song song hóa dữ liệu (Data Parallelism - DP):** Mỗi GPU giữ bản sao mô hình, nạp các lô dữ liệu (Batch) khác nhau.
2. **Song song hóa tensor (Tensor Parallelism - TP):** Cắt ma trận trọng số của từng lớp Attention theo hàng hoặc theo cột.
3. **Song song hóa đường ống (Pipeline Parallelism - PP):** Chia các lớp (Layers) của mạng nơ-ron lần lượt qua các GPU nối tiếp nhau.

## 3. Cấu Hình DeepSpeed ZeRO-3 JSON Chuẩn Mực
```json
{
  "train_batch_size": "auto",
  "train_micro_batch_size_per_gpu": "auto",
  "gradient_accumulation_steps": "auto",
  "bf16": {
    "enabled": true
  },
  "zero_optimization": {
    "stage": 3,
    "overlap_comm": true,
    "contiguous_gradients": true,
    "sub_group_size": 1000000000,
    "reduce_bucket_size": "auto",
    "stage3_prefetch_bucket_size": "auto",
    "stage3_param_persistence_threshold": "auto"
  }
}
```

## 4. Tiêu Chuẩn Vận Hành Cụm Siêu Máy Tính
- Luôn bật định dạng số học dấu phẩy động não bộ Bfloat16 (BF16) để ổn định gradient mà không bị tràn số underflow như FP16.
- Sử dụng thuật toán FlashAttention-3 để tính toán Attention trực tiếp trong SRAM mà không lưu ma trận trung gian $N \times N$ xuống VRAM.
