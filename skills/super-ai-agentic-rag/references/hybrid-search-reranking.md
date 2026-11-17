# Kỹ Thuật Hybrid Search RRF & Context Engineering (Agentic RAG)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Kế thừa từ thực nghiệm: VinUni Day 06 (Data Ingestion) & Day 07 (Context Engineering)  
> Mục tiêu: Tối ưu retrieval accuracy (Hit@3 = 100%), loại bỏ ảo giác bằng cơ chế Abstention

## 1. Tổng Quan Kiến Trúc Hybrid Retrieval
Tìm kiếm thông tin chỉ bằng Vector (Dense Retrieval) dễ bỏ sót các từ khóa chuyên ngành, mã hiệu hoặc từ viết tắt. Ngược lại, tìm kiếm thuần từ khóa (BM25) không hiểu được ngữ cảnh ngữ nghĩa. Giải pháp cấp sản xuất là kết hợp cả hai bằng thuật toán **Reciprocal Rank Fusion (RRF)**:

$$RRF(d) = \sum_{m \in M} \frac{1}{k + r_m(d)}$$

Trong đó:
- $M$: Tập các phương pháp tìm kiếm (Dense ChromaDB và Lexical BM25Okapi).
- $k$: Hằng số làm mượt (mặc định chọn $k=60$).
- $r_m(d)$: Thứ hạng của tài liệu $d$ trong danh sách trả về của phương pháp $m$.

## 2. Quy Chuẩn Context Engineering & Chống Ảo Giác
1. **Ngân Sách Ngữ Cảnh (Context Budget):** Giới hạn độ dài ngữ cảnh đưa vào LLM từ 800 đến 1400 ký tự. Không nhồi nhét tài liệu dài vượt ngưỡng để tránh loãng sự chú ý (Lost in the Middle).
2. **Khử Trùng Lặp (Deduplication):** Khi gộp kết quả từ nhiều nguồn tìm kiếm, chỉ giữ lại một bản duy nhất dựa theo `chunk_id`.
3. **Cấu Trúc Trích Dẫn Nguồn (Structured Citations):**
   Mọi bằng chứng đưa vào prompt đều phải đóng gói theo cú pháp:
   `[chunk_id | file_nguon | trang_so]: noi_dung_doan_trich`
4. **Cơ Chế Abstention (Từ Chối Trả Lời Khi Thiếu Bằng Chứng):**
   Nếu điểm retrieval của top-1 dưới ngưỡng tin cậy, hoặc nội dung không chứa câu trả lời trực tiếp, Agent bắt buộc phải trả về trạng thái `abstain` kèm thông báo: *"Tài liệu hiện tại không chứa thông tin để trả lời câu hỏi này"*. Tuyệt đối không suy đoán.

## 3. Các Lỗi Phổ Biến & Cách Khắc Phục
- ⚠️ **Lỗi:** BM25 không khớp từ tiếng Việt do lỗi mã hóa Unicode (NFD và NFC lẫn lộn).
  - *Khắc phục:* Chuẩn hóa toàn bộ câu truy vấn và văn bản corpus về `unicodedata.normalize('NFC', text)` trước khi lập chỉ mục BM25.
- ⚠️ **Lỗi:** Tràn context window khi Agent tìm kiếm lặp nhiều vòng (multi-hop).
  - *Khắc phục:* Thiết lập giới hạn tối đa 3 vòng tìm kiếm (`max_hops=3`) và cắt tỉa ngữ cảnh cũ trước mỗi lượt suy luận.

## 4. Mẫu Cấu Trúc Triển Khai RRF Bằng Python
```python
"""Thuật toán Reciprocal Rank Fusion kết hợp Dense và Lexical Search."""
from typing import Any, Dict, List


def reciprocal_rank_fusion(
    dense_results: List[Dict[str, Any]],
    bm25_results: List[Dict[str, Any]],
    k: int = 60,
    top_n: int = 3,
) -> List[Dict[str, Any]]:
    """Xếp hạng lại các chunk tài liệu theo thuật toán RRF.

    Args:
        dense_results: Danh sách kết quả từ ChromaDB (đã sắp xếp).
        bm25_results: Danh sách kết quả từ BM25 (đã sắp xếp).
        k: Hằng số làm mượt (mặc định 60).
        top_n: Số lượng chunk tối đa trả về.

    Returns:
        Danh sách chunk được xếp hạng lại theo điểm RRF giảm dần.
    """
    scores: Dict[str, float] = {}
    chunk_map: Dict[str, Dict[str, Any]] = {}

    for rank, item in enumerate(dense_results, start=1):
        cid = item["chunk_id"]
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
        chunk_map[cid] = item

    for rank, item in enumerate(bm25_results, start=1):
        cid = item["chunk_id"]
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
        chunk_map[cid] = item

    sorted_chunks = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [chunk_map[cid] for cid, _ in sorted_chunks[:top_n]]
```
