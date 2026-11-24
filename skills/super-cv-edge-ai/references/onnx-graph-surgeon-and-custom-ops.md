# Cẩm Nang Phẫu Thuật Đồ Thị ONNX & Custom Plugin TensorRT

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Phẫu thuật đồ thị ONNX (ONNX GraphSurgeon):** Thư viện Python mạnh mẽ của NVIDIA cho phép bạn "mổ xẻ" mô hình AI, cắt bỏ các tầng toán tử không được hỗ trợ, thay thế hoặc chèn thêm các toán tử tùy biến (Custom Operators).
- **Ẩn dụ đời sống:** Giống như một ca phẫu thuật ghép nối mạch máu: khi dòng chảy dữ liệu trong mô hình gặp một đoạn tắc nghẽn (toán tử lạ mà phần cứng không hiểu), ta cắt bỏ đoạn đó và nối vào một ống dẫn nhân tạo siêu tốc do chính mình gia công.
- **Custom Plugin TensorRT:** Đoạn mã C++ CUDA được biên dịch thành thư viện động (.so hoặc .dll) để chạy các lớp mạng đặc thù với tốc độ phần cứng tối đa.

## 2. Quy Trình Cắt Bỏ & Thay Thế Node Trên Đồ Thị
```python
import onnx_graphsurgeon as gs
import onnx

def replace_unsupported_node(model_path: str, output_path: str) -> None:
    """
    Phẫu thuật đồ thị ONNX: thay thế cụm toán tử phức tạp bằng một Plugin duy nhất.
    
    Args:
        model_path: Đường dẫn file mô hình ONNX gốc.
        output_path: Đường dẫn lưu file ONNX sau khi phẫu thuật.
    """
    graph = gs.import_onnx(onnx.load(model_path))
    
    # Tìm kiếm các node cần thay thế
    for node in graph.nodes:
        if node.op == "CustomActivation":
            # Đổi tên toán tử sang Plugin TensorRT tương ứng
            node.op = "TRT_CustomActivation_Plugin"
            node.attrs["plugin_version"] = "1"
    
    # Dọn dẹp đồ thị (loại bỏ các tensor cô lập)
    graph.cleanup().toposort()
    
    onnx.save(gs.export_onnx(graph), output_path)
```

## 3. Khung Khởi Tạo TensorRT Plugin Bằng C++
```cpp
#include <NvInfer.h>
#include <cuda_runtime.h>

class CustomVisionPlugin : public nvinfer1::IPluginV2DynamicExt {
public:
    int32_t enqueue(const nvinfer1::PluginTensorDesc* inputDesc,
                    const nvinfer1::PluginTensorDesc* outputDesc,
                    const void* const* inputs, void* const* outputs,
                    void* workspace, cudaStream_t stream) noexcept override {
        // Gọi trực tiếp nhân CUDA tính toán của bạn với stream GPU
        return 0;
    }
};
```

## 4. Tiêu Chuẩn An Toàn Khi Triển Khai
- Sau khi phẫu thuật đồ thị, bắt buộc phải chạy bộ kiểm tra sai số số học (Numerical Parity Check) so với PyTorch để đảm bảo sai số không vượt quá 0.0001.
- Đảm bảo Plugin không bị rò rỉ bộ nhớ (Memory Leak) trong suốt quá trình chạy suy luận liên tục 24/7 trên xe bãi đỗ.
