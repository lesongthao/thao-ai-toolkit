# Phát Hiện & Theo Dõi Đối Tượng Thời Gian Thực (Object Detection & ByteTrack)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nhận diện và theo dõi liên tục các đối tượng (xe hơi, xe máy, người đi bộ) trong luồng video mà không bị nhảy ID khi vật thể bị che khuất tạm thời hoặc di chuyển nhanh.

---

## 1. Bản Chất Của Tracking So Với Detection Thuần Túy (Theo Feynman)

- **Phát hiện đối tượng *(Object Detection)*:** Giống như một người chụp từng bức ảnh rời rạc. Ở khung hình số 1 thấy một chiếc xe VinFast, ở khung hình số 2 lại thấy một chiếc xe VinFast. Nhưng người này **không biết** chiếc xe ở khung hình 2 có phải là chiếc xe ở khung hình 1 hay không!
- **Theo dõi đối tượng *(Object Tracking)*:** Giống như một bảo vệ bãi đỗ xe theo dõi bằng mắt liên tục. Anh bảo vệ dán nhãn: *"Đây là chiếc xe mang ID #101"*. Dù chiếc xe rẽ trái, rẽ phải hay bị cái cây che khuất nửa thân xe trong 1 giây, khi nó xuất hiện lại, anh bảo vệ vẫn nhận ra: *"Đúng nó rồi, vẫn là xe ID #101"*.

---

## 2. Mã Mẫu: Tích Hợp YOLOv8 Với Bộ Theo Dõi ByteTrack

```python
"""Module phát hiện và theo dõi phương tiện giao thông liên tục bằng ByteTrack."""

from typing import Dict, List, Tuple
import cv2
import numpy as np
from ultralytics import YOLO


class VehicleTrackerPipeline:
    """Pipeline phát hiện và bám đuổi phương tiện giao thông trên camera."""

    def __init__(self, model_weight: str = "yolov8n.pt") -> None:
        self.model = YOLO(model_weight)
        # Bảng ánh xạ lớp xe cần theo dõi (COCO: 2=car, 3=motorcycle, 5=bus, 7=truck)
        self.target_classes: List[int] = [2, 3, 5, 7]

    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict[str, int]]]:
        """Xử lý 1 khung hình, vẽ khung bao và định danh ID cho từng xe.

        Args:
            frame: Ảnh đầu vào từ OpenCV BGR.

        Returns:
            Tuple[np.ndarray, List[Dict[str, int]]]: (Ảnh đã vẽ bounding box, Danh sách ID xe).
        """
        # Sử dụng tracker ByteTrack tích hợp sẵn trong Ultralytics
        results = self.model.track(
            source=frame,
            persist=True,  # Giữ trạng thái theo dõi qua các khung hình liên tiếp
            classes=self.target_classes,
            tracker="bytetrack.yaml",
            verbose=False,
        )

        detected_vehicles: List[Dict[str, int]] = []
        annotated_frame = frame.copy()

        if results and results[0].boxes and results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.int().cpu().numpy()
            classes = results[0].boxes.cls.int().cpu().numpy()

            for box, track_id, cls_id in zip(boxes, track_ids, classes):
                x1, y1, x2, y2 = map(int, box)
                detected_vehicles.append({"track_id": int(track_id), "class_id": int(cls_id)})

                # Vẽ khung màu xanh ngọc lục bảo (Emerald) chuẩn giao diện tươi sáng
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 200, 100), 2)
                label = f"ID: #{track_id} Cls: {cls_id}"
                cv2.putText(
                    annotated_frame,
                    label,
                    (x1, max(20, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 200, 100),
                    2,
                )

        return annotated_frame, detected_vehicles
```

---

## 3. Quy Tắc Kỹ Thuật Đảm Bảo Độ Mượt
1. **Khử hiện tượng nhảy ID (ID Switch):** ByteTrack sử dụng cả các hộp bao có độ tin cậy thấp *(Low-confidence boxes)* ở bước 2 thay vì vứt bỏ, giúp duy trì ID khi xe bị khuất bóng râm hoặc sương mù.
2. **Khống chế FPS:** Chạy mô hình ở độ phân giải $640 \times 640$ để duy trì tốc độ xử lý trên CPU máy tính từ 25 đến 30 FPS.
