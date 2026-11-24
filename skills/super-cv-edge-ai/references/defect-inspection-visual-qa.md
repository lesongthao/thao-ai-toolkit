# Kiểm Tra Khuyết Tật Bề Mặt & Ngoại Quan Sản Phẩm (Defect Inspection Visual QA)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Phát hiện các vết trầy xước trên thân vỏ xe, biến dạng kim loại hoặc khuyết tật bề mặt bằng thuật toán trừ nền thích nghi và khoanh vùng đường bao *(Contour Analysis)*.

---

## 1. Bản Chất Kiểm Định Ngoại Quan Tự Động (Theo Feynman)

- **Người công nhân kiểm định:** Mắt nhìn liên tục 8 tiếng một ngày sẽ bị mỏi, hoa mắt và bỏ sót các vết xước nhỏ $0.5\text{mm}$.
- **Hệ thống Visual QA:** Giống như một **kính hiển vi điện tử tự động**:
  - Chụp ảnh sản phẩm dưới ánh sáng chuẩn hóa.
  - Lấy ảnh mẫu hoàn hảo *(Golden Reference)* trừ đi ảnh sản phẩm hiện tại.
  - Những điểm nào khác biệt vượt ngưỡng độ sáng $\rightarrow$ Khoanh vùng cảnh báo đỏ ngay lập tức!

---

## 2. Mã Mẫu: Phát Hiện Vết Trầy Xước Bằng Trừ Ảnh & Lọc Hình Thái Học (Morphology)

```python
"""Module phát hiện khuyết tật bề mặt bằng phép trừ ảnh và toán tử hình thái học."""

from typing import List, Tuple
import cv2
import numpy as np


class SurfaceDefectDetector:
    """Phát hiện vết xước hoặc dị vật trên bề mặt phẳng kim loại."""

    def __init__(self, min_defect_area: int = 50) -> None:
        self.min_defect_area = min_defect_area

    def detect_scratches(
        self,
        golden_image: np.ndarray,
        sample_image: np.ndarray,
    ) -> Tuple[np.ndarray, List[Tuple[int, int, int, int]]]:
        """So sánh ảnh mẫu với ảnh thực tế để tìm vị trí khuyết tật.

        Args:
            golden_image: Ảnh chuẩn của sản phẩm hoàn hảo (Ảnh xám).
            sample_image: Ảnh của sản phẩm cần kiểm tra (Ảnh xám).

        Returns:
            Tuple[np.ndarray, List[Tuple[int, int, int, int]]]: (Ảnh kết quả khoanh vùng, Hộp bao khuyết tật).
        """
        # 1. Tính toán hiệu số tuyệt đối giữa 2 ảnh
        diff = cv2.absdiff(golden_image, sample_image)

        # 2. Phân ngưỡng nhị phân nhạy bén (Otsu Thresholding)
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

        # 3. Phép đóng hình thái học để nối liền các đốm xước nhỏ
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        # 4. Tìm các đường bao (Contours) có diện tích lớn hơn ngưỡng lọc nhiễu
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        defect_boxes = []
        result_visual = cv2.cvtColor(sample_image, cv2.COLOR_GRAY2BGR)

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area >= self.min_defect_area:
                x, y, w, h = cv2.boundingRect(cnt)
                defect_boxes.append((x, y, w, h))
                # Vẽ viền đỏ nổi bật cảnh báo lỗi
                cv2.rectangle(result_visual, (x, y), (x + w, y + h), (0, 0, 255), 2)

        return result_visual, defect_boxes
```

---

## 3. Quy Chuẩn Triển Khai Trong Xưởng Sản Xuất
- **Ánh sáng đồng đều:** Sử dụng đèn LED vòng *(Ring Light)* hoặc thanh LED chiếu nghiêng để vết xước nổi bật bóng đổ rõ nhất.
