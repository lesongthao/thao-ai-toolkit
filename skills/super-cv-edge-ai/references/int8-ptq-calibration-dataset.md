# Lượng Tử Hóa INT8 Sau Huấn Luyện (PTQ) & Tập Hiệu Chuẩn (Calibration Dataset)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nén kích thước mô hình Deep Learning giảm 4 lần (ví dụ từ 20MB xuống 5MB) và tăng tốc suy luận gấp 2-3 lần trên CPU/Edge AI bằng lượng tử hóa số nguyên 8-bit mà không làm tụt độ chính xác mAP.

---

## 1. Bản Chất Của Lượng Tử Hóa INT8 (Theo Feynman)

- **Số thực 32-bit (FP32):** Mỗi trọng số mô hình được ghi bằng một số thập phân siêu dài (ví dụ: $0.14285714...$). Máy tính phải tốn 4 byte RAM và nhiều chu kỳ vi xử lý phức tạp để tính toán.
- **Số nguyên 8-bit (INT8):** Giống như **làm tròn tiền khi đi siêu thị**. Thay vì tính đến từng xu, ta chia đều dải giá trị $[-1.0, 1.0]$ thành 256 nấc số nguyên từ $-128$ đến $+127$.
- **Tại sao cần Tập Hiệu Chuẩn (Calibration Dataset)?** Nếu không nạp 100-200 bức ảnh thực tế để "thử nghiệm phân phối độ sáng", việc làm tròn sẽ bị lệch dải $\rightarrow$ Mô hình bị mù màu hoặc đoán sai!

---

## 2. Mã Mẫu: Xuất Mô Hình ONNX Lượng Tử Hóa INT8 Có Hiệu Chuẩn

```python
"""Module nén mô hình ONNX sang INT8 bằng ONNX Runtime Quantization."""

from pathlib import Path
from typing import List
import numpy as np
import onnxruntime as ort
from onnxruntime.quantization import CalibrationDataReader, QuantFormat, QuantType, quantize_static


class DummyCalibrationDataReader(CalibrationDataReader):
    """Bộ nạp dữ liệu đại diện phục vụ hiệu chuẩn dải số nguyên INT8."""

    def __init__(self, sample_count: int = 100) -> None:
        self.sample_count = sample_count
        self.current_idx = 0
        # Tạo dữ liệu giả lập chuẩn 1x3x640x640 (Trong thực tế nạp từ thư mục ảnh dataset/val)
        self.data_list = [np.random.randn(1, 3, 640, 640).astype(np.float32) for _ in range(sample_count)]

    def get_next(self) -> Any:
        if self.current_idx < self.sample_count:
            data = {"images": self.data_list[self.current_idx]}
            self.current_idx += 1
            return data
        return None


def quantize_model_to_int8(input_onnx: str, output_onnx: str) -> None:
    """Thực hiện lượng tử hóa tĩnh (Static Quantization) giữ nguyên độ chính xác."""
    dr = DummyCalibrationDataReader(sample_count=100)
    quantize_static(
        model_input=input_onnx,
        model_output=output_onnx,
        calibration_data_reader=dr,
        quant_format=QuantFormat.QDQ,
        per_channel=True,  # Lượng tử hóa theo từng kênh tích chập tăng độ chính xác
        weight_type=QuantType.QInt8,
    )
    print(f"Đã xuất mô hình INT8 siêu nhẹ thành công: {output_onnx}")
```

---

## 3. Quy Tắc Nghiệm Thu Lượng Tử Hóa (VinFast Standard)
- Sai số độ chính xác mAP giữa mô hình FP32 gốc và mô hình INT8 nén **không được vượt quá 1.5%**.
