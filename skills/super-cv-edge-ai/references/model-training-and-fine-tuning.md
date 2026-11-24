# Quy Trình Huấn Luyện Mô Hình (Training) & Tinh Chỉnh (Fine-Tuning) Chuẩn Mực

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nắm vững chu trình huấn luyện mô hình học máy và thị giác máy tính (YOLOv8/v11) và tinh chỉnh mô hình ngôn ngữ lớn bằng kỹ thuật LoRA/QLoRA tiết kiệm VRAM.

---

## 1. Bản Chất Của Training Và Fine-Tuning (Theo Feynman)

- **Huấn luyện từ đầu *(Training from Scratch)*:** Giống như dạy một đứa trẻ sơ sinh từ con số không: bắt đầu từ bảng chữ cái, nhận biết màu sắc, phân biệt đồ vật. Rất tốn kém (cần hàng triệu bức ảnh và cụm máy chủ GPU hàng tỷ đồng).
- **Học chuyển giao *(Transfer Learning)* & Tinh chỉnh *(Fine-Tuning)*:** Giống như tuyển một **Bác sĩ đa khoa** đã học xong 6 năm y khoa, sau đó chỉ cần huấn luyện thêm 3 tháng chuyên sâu về **Chẩn đoán hình ảnh X-quang phổi**. Mô hình đã có sẵn khả năng nhìn nhận thế giới, ta chỉ "mớm" thêm dữ liệu đặc thù của dự án (ví dụ: biển số xe Việt Nam hoặc quy chuẩn VinFast).
- **LoRA *(Low-Rank Adaptation)*:** Thay vì sửa đổi toàn bộ hàng tỷ trọng số của mô hình lớn, ta chỉ gắn thêm một vài "kẹp ghim" ma trận nhỏ ở bên ngoài để điều chỉnh hành vi. Giảm 90% dung lượng bộ nhớ VRAM cần thiết!

---

## 2. Mã Mẫu: Huấn Luyện Transfer Learning Với YOLOv8 Bằng Python

```python
"""Kịch bản huấn luyện mô hình nhận diện vật thể YOLOv8 với tham số tối ưu."""

from pathlib import Path
from typing import Dict, Any
from ultralytics import YOLO


def train_custom_detector(
    data_yaml_path: str = "dataset/data.yaml",
    base_model: str = "yolov8n.pt",
    epochs: int = 50,
    img_size: int = 640,
    batch_size: int = 16,
) -> Dict[str, Any]:
    """Khởi chạy quá trình huấn luyện mô hình trên tập dữ liệu tùy chỉnh.

    Args:
        data_yaml_path: Đường dẫn tệp cấu hình đường dẫn train/val và số lớp nhãn.
        base_model: Trọng số tiền huấn luyện (Pretrained weights).
        epochs: Số chu kỳ huấn luyện (Số lượt học lại toàn bộ dữ liệu).
        img_size: Kích thước cạnh ảnh chuẩn hóa (Pixel).
        batch_size: Số lượng ảnh nạp vào GPU trong một lần tính toán gradient.

    Returns:
        Dict[str, Any]: Thống kê kết quả huấn luyện sau khi hoàn tất.
    """
    model = YOLO(base_model)

    # Khởi chạy huấn luyện có tăng cường dữ liệu tự động (Augmentation)
    results = model.train(
        data=data_yaml_path,
        epochs=epochs,
        imgsz=img_size,
        batch=batch_size,
        patience=10,        # Dừng sớm nếu sau 10 epochs không tiến bộ (Early Stopping)
        save=True,          # Tự động lưu trọng số tốt nhất (best.pt)
        device="0",         # Chạy trên GPU 0 (hoặc "cpu" nếu không có card rời)
        workers=4,          # Số luồng nạp dữ liệu đa luồng
        optimizer="AdamW",  # Thuật toán tối ưu hóa thích ứng
        lr0=0.001,          # Tốc độ học ban đầu (Initial Learning Rate)
        verbose=True,
    )

    return {"status": "success", "best_weights": str(Path("runs/detect/train/weights/best.pt"))}
```

---

## 3. Các Lỗi Thường Gặp Khi Huấn Luyện & Cách Khắc Phục
1. **Hiện tượng học vẹt *(Overfitting)*:** Mô hình đạt điểm tuyệt đối 100% trên tập train nhưng khi ra ảnh thực tế thì đoán sai bét.
   - *Cách khắc phục:* Bật tăng cường ảnh *(Data Augmentation: xoay nhẹ, đổi độ sáng, cắt cúp)* và thêm cơ chế dừng sớm *(Early Stopping)*.
2. **Hiện tượng học chưa tới *(Underfitting)*:** Cả tập train và tập val đều có độ chính xác thấp.
   - *Cách khắc phục:* Tăng số epoch huấn luyện, giảm tốc độ học *(Learning Rate)*, hoặc chuyển từ model `nano (n)` lên model `small (s)`.
