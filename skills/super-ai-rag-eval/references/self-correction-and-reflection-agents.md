# Cẩm Nang Tác Tử Tự Phản Tư & Sửa Lỗi (Reflexion & LATS Agents)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Tác tử tự phản tư (Reflection Agent):** Cơ chế giúp mô hình AI tự xem lại kết quả vừa tạo ra của mình, phát hiện chỗ sai sót và tự sửa lại trước khi đưa cho người dùng.
- **Cây tìm kiếm tác tử ngôn ngữ (Language Agent Tree Search - LATS):** Kết hợp khả năng suy luận của LLM với thuật toán tìm kiếm cây Monte Carlo (MCTS), cho phép Agent thử nghiệm nhiều phương án trong đầu, chấm điểm từng bước và chỉ chọn lộ trình tối ưu nhất.
- **Ẩn dụ đời sống:** Giống như một kỳ thủ cờ vua: trước khi đặt quân cờ xuống bàn, anh ta tính toán trước 3 đến 5 nước đi trong đầu, thấy nước đi nào dính bẫy thì loại bỏ ngay, chỉ đi nước cờ có xác suất thắng cao nhất.

## 2. Vòng Lặp Phản Tư Tự Sửa Lỗi (Self-Correction Loop)
```text
[Tác vụ lập trình] ──> [Sinh mã nguồn (Generate Code)]
                              │
                              ▼
                     [Chạy bài kiểm thử (Run Tests)]
                              │
            ┌─────────────────┴─────────────────┐
            ▼ (Thất bại / Failed)               ▼ (Thành công / Passed)
    [Trích xuất lỗi (Traceback)]         [Nghiệm thu hoàn tất]
            │
            ▼
    [Tự phản tư (Reflect on Cause)]
            │
            ▼
    [Sửa đổi mã nguồn (Patch Code)]
            │
            └──> (Quay lại kiểm thử)
```

## 3. Khung Code Phản Tư Lỗi Tự Động (Python 3.12)
```python
from dataclasses import dataclass

@dataclass
class ReflectionAttempt:
    """Lưu trữ lịch sử phản tư và tự chữa lành lỗi của tác tử."""
    code_version: str
    error_log: str
    root_cause_analysis: str
    suggested_fix: str

def formulate_reflection_prompt(attempt: ReflectionAttempt) -> str:
    """
    Tạo câu lệnh phản tư chuyên sâu để sửa lỗi lập trình.
    
    Args:
        attempt: Dữ liệu lần thử thất bại vừa qua.
    Returns:
        Chuỗi câu lệnh chuẩn hóa bằng tiếng Việt hướng dẫn mô hình sửa lỗi.
    """
    return (
        f"LẦN KIỂM THỬ THẤT BẠI VỚI LỖI:\n{attempt.error_log}\n\n"
        f"PHÂN TÍCH NGUYÊN NHÂN GỐC RỄ:\n{attempt.root_cause_analysis}\n\n"
        f"YÊU CẦU: Hãy viết lại mã nguồn khắc phục triệt để lỗi trên. "
        f"Tuyệt đối không lặp lại giải pháp cũ đã thất bại."
    )
```

## 4. Tiêu Chuẩn Kiểm Soát Ngân Sách
- Giới hạn tối đa 3 vòng lặp phản tư để tránh cạn kiệt token hoặc rơi vào vòng lặp vô tận.
- Khi vượt quá 3 lần sửa mà vẫn lỗi, Agent phải chủ động dừng lại và báo cáo yêu cầu con người can thiệp.
