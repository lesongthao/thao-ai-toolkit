# Cẩm Nang Cấu Hình GPU Passthrough Cho Docker (NVIDIA Container)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Bộ công cụ container NVIDIA (NVIDIA Container Toolkit):** Tiện ích mở rộng cho phép các ứng dụng Deep Learning (PyTorch, TensorFlow, TensorRT) chạy bên trong Docker Container có thể truy cập trực tiếp vào phần cứng card đồ họa GPU máy chủ.
- **Ẩn dụ đời sống:** Container mặc định giống như một căn phòng kín không cửa sổ, không thấy được card đồ họa ngoài sân; NVIDIA Container Toolkit giống như đục một đường hầm riêng tốc độ cao (PCIe Tunnel) nối thẳng từ card đồ họa vào phòng cho mô hình sử dụng.
- **Biến môi trường điều khiển phần cứng:** Cấu hình `NVIDIA_VISIBLE_DEVICES=all` chỉ định container được phép dùng toàn bộ GPU, và `NVIDIA_DRIVER_CAPABILITIES=compute,utility` mở quyền tính toán toán học ma trận.

## 2. Kiểm Tra Môi Trường Trên Máy Chủ Trước Khi Khởi Chạy
```bash
# 1. Xác minh driver card đồ họa NVIDIA trên máy chủ
nvidia-smi

# 2. Kiểm tra bộ công cụ NVIDIA Container Toolkit đã nhận diện Docker runtime
docker run --rm --gpus all nvidia/cuda:12.2.0-base-ubuntu22.04 nvidia-smi
```

## 3. Mẫu Cấu Hình GPU Cho PyTorch Trong docker-compose.yml
```yaml
version: '3.8'

services:
  edge-ai-inference:
    image: pytorch/pytorch:2.3.0-cuda12.1-cudnn8-runtime
    restart: unless-stopped
    command: python -B run_vision_inference.py
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - CUDA_DEVICE_ORDER=PCI_BUS_ID
    volumes:
      - ./models:/workspace/models
    shm_size: '4gb' # Mở rộng Shared Memory để chống lỗi bus error DataLoader
```

## 4. Tiêu Chuẩn Thực Chiến Dành Cho Kỹ Sư AI
- Bắt buộc tăng tham số bộ nhớ chia sẻ `shm_size` (tối thiểu 4GB) để tránh lỗi đứt gãy luồng `DataLoader` khi huấn luyện mô hình sâu đa tiến trình (`num_workers > 0`).
- Đảm bảo phiên bản CUDA Driver trên máy chủ luôn cao hơn hoặc bằng phiên bản CUDA Toolkit đóng gói trong Docker Image.\n