# Tăng Tốc Suy Luận AI Bằng NVIDIA TensorRT (Engine Optimization)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Chuyển đổi mô hình Deep Learning thành tệp nhị phân `.engine` tối ưu riêng cho phần cứng GPU NVIDIA (Jetson Orin, RTX) với tốc độ tăng tốc gấp 3 đến 5 lần so với PyTorch gốc.

---

## 1. Bản Chất Của TensorRT (Theo Feynman)

- **PyTorch thông thường:** Giống như một người vừa nấu ăn vừa mở sách công thức: mỗi bước (Layer) lại phải gọi Python giải thích $\rightarrow$ Tốn thời gian giao tiếp giữa CPU và GPU.
- **NVIDIA TensorRT:** Giống như một **dây chuyền đúc khuôn kim loại sẵn**:
  - Nó "gộp" các phép tính liên tiếp lại với nhau *(Layer Fusion: Conv + Bias + ReLU thành 1 lệnh duy nhất)*.
  - Nó loại bỏ hoàn toàn các nhánh tính toán thừa thãi *(Dead code elimination)*.
  - Nó ép mô hình chạy thẳng bằng mã máy CUDA cực đại!

---

## 2. Lệnh CLI Chuẩn: Chuyển Đổi ONNX Sang TensorRT Engine

Sử dụng công cụ `trtexec` tích hợp sẵn trong bộ cài đặt TensorRT:

```bash
# 1. Chuyển đổi mô hình ONNX sang TensorRT Engine với chế độ FP16 (Nửa độ chính xác)
trtexec --onnx=yolov8n.onnx \
        --saveEngine=yolov8n_fp16.engine \
        --fp16 \
        --workspace=2048 \
        --avgRuns=100

# 2. Chuyển đổi với chế độ INT8 có tập hiệu chuẩn (Calibration Cache)
trtexec --onnx=yolov8n.onnx \
        --saveEngine=yolov8n_int8.engine \
        --int8 \
        --calib=calibration.cache
```

---

## 3. Quy Tắc Triển Khai Trên NVIDIA Jetson (Xe Ô Tô & Robot)
1. **Khóa tần số GPU (Jetson Clocks):** Trước khi chạy thử nghiệm đo lường hiệu năng, bắt buộc phải chạy lệnh `sudo jetson_clocks` để ép quạt tản nhiệt và xung nhịp GPU chạy tối đa, tránh bị tụt xung khi nhiệt độ tăng.
2. **Kích thước Batch cố định:** Trên xe hơi, dữ liệu camera truyền về từng khung hình một, do đó luôn khóa kích thước `batch=1` để đạt độ trễ tối thiểu $(< 15\text{ms})$.
