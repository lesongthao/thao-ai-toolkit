# Quản Trị ChromaDB Cấp Sản Xuất & Tinh Chỉnh Chỉ Mục HNSW

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Xây dựng kho lưu trữ vector nhúng *(Vector Database)* bền vững trên ổ cứng với ChromaDB theo chuẩn VinUni Day 06, tối ưu hóa chỉ mục HNSW để tìm kiếm dưới 15ms trên hàng trăm ngàn tài liệu.

---

## 1. Bản Chất Chỉ Mục HNSW Trong Tìm Kiếm Vector (Theo Feynman)

- **Tìm kiếm vét cạn (Flat Search):** Giống như tìm một người trong một thành phố 1 triệu dân bằng cách đi gõ cửa từng nhà một $\rightarrow$ Siêu chậm!
- **HNSW (Hierarchical Navigable Small World):** Giống như một **mạng lưới xã hội đa tầng**:
  - Tầng trên cùng: Chỉ kết nối giữa các thành phố lớn (Hà Nội, Đà Nẵng, TP.HCM).
  - Tầng giữa: Kết nối giữa các quận/huyện.
  - Tầng đáy: Kết nối từng con phố ngõ hẻm.
  - Khi tìm kiếm, thuật toán nhảy nhanh qua các thành phố lớn rồi mới hạ cánh xuống đúng con hẻm gần nhất $\rightarrow$ Tìm kiếm siêu tốc chỉ qua vài bước nhảy!

---

## 2. Mã Mẫu Python: Khởi Tạo ChromaDB Bền Vững (Persistent Client)

```python
"""Module khởi tạo và truy vấn ChromaDB với bộ lọc Metadata chặt chẽ."""

from typing import Any, Dict, List, Optional
import chromadb
from chromadb.config import Settings


class ProductionChromaManager:
    """Quản trị Vector Store ChromaDB cấp sản xuất cho hệ thống RAG."""

    def __init__(self, persist_directory: str = "./chroma_db_store") -> None:
        # Khởi tạo client lưu dữ liệu bền vững xuống ổ cứng, tắt báo cáo telemtry ẩn
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False),
        )

    def get_or_create_collection(self, collection_name: str = "vinuni_knowledge_base"):
        """Tạo hoặc lấy bộ sưu tập vector với cấu hình chỉ mục HNSW tối ưu."""
        return self.client.get_or_create_collection(
            name=collection_name,
            metadata={
                "hnsw:space": "cosine",       # Đo khoảng cách bằng góc Cosine (-1 đến 1)
                "hnsw:construction_ef": 128,  # Độ sâu khi xây dựng đồ thị (Càng cao càng chuẩn)
                "hnsw:M": 16,                 # Số liên kết tối đa giữa các điểm nơ-ron
            },
        )

    def search_with_filter(
        self,
        collection,
        query_embeddings: List[float],
        source_filter: str,
        top_k: int = 3,
    ) -> Dict[str, Any]:
        """Tìm kiếm vector kết hợp bộ lọc Metadata (Where clause)."""
        return collection.query(
            query_embeddings=[query_embeddings],
            n_results=top_k,
            where={"source": source_filter}, # Lọc chính xác tài liệu nguồn
        )
```

---

## 3. Quy Tắc Khi Chọn Thước Đo Khoảng Cách
- Chọn `"hnsw:space": "cosine"` khi sử dụng các mô hình embeddings hiện đại (như text-embedding-3-small hoặc BGE-M3) vì chúng đã được chuẩn hóa độ dài vector.
