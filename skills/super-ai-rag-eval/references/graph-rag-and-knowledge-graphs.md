# Cẩm Nang RAG Đồ Thị Tri Thức (GraphRAG & Knowledge Graphs)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **RAG Đồ thị (GraphRAG):** Kỹ thuật kết hợp giữa tìm kiếm tương đồng véc-tơ (Vector Search) và mạng lưới liên kết thực thể (Knowledge Graph).
- **Ẩn dụ đời sống:** Vector RAG giống như việc bạn tìm trong thư viện những cuốn sách có bìa hoặc từ khóa giống nhau. GraphRAG giống như việc bạn nhìn vào gia phả hoặc sơ đồ mạng lưới quan hệ: bạn biết chính xác ông A là bố của ông B, và ông B đang giữ chìa khóa nhà của ông C.
- **Thuật toán phân cụm Leiden (Leiden Community Detection):** Gom các nút mạng có mối quan hệ gắn bó khăng khít thành các cụm chủ đề lớn, giúp AI tóm tắt được toàn bộ bức tranh dự án mà không bị sót ngữ cảnh.

## 2. Kiến Trúc Truy Vấn Lai Ghép (Hybrid Cypher + Vector Search)
```text
[Câu hỏi người dùng]
       │
  ┌────┴──────────────────────────┐
  ▼                               ▼
[Vector Embedding Search]       [Trích xuất Thực thể Entity Extraction]
  │ (Tìm đoạn văn tương tự)       │ (Xác định Node nguồn & quan hệ)
  │                               ▼
  │                             [Truy vấn Đồ thị Cypher (Neo4j / KùzuDB)]
  │                               │ (Mở rộng 2 bước nhảy 2-hop neighbors)
  └───────────────┬───────────────┘
                  ▼
   [Hợp nhất dữ liệu & Sinh câu trả lời chuẩn xác]
```

## 3. Mẫu Truy Vấn Đồ Thị Bằng Python KùzuDB
```python
import kuzu
from typing import Any

def query_subsystem_dependencies(db_path: str, component_name: str) -> list[dict[str, Any]]:
    """
    Truy vấn các linh kiện phụ thuộc trong hệ thống nhúng từ đồ thị KùzuDB.
    
    Args:
        db_path: Đường dẫn cơ sở dữ liệu nhúng Kùzu.
        component_name: Tên linh kiện cần truy vết (ví dụ: 'MCU_ESP32').
    Returns:
        Danh sách các linh kiện và mối quan hệ phụ thuộc.
    """
    database = kuzu.Database(db_path)
    connection = kuzu.Connection(database)
    
    cypher_query = (
        "MATCH (c:Component {name: $name})-[r:DEPENDS_ON]->(target:Component) "
        "RETURN target.name AS dependency, target.voltage AS voltage"
    )
    response = connection.execute(cypher_query, {"name": component_name})
    results: list[dict[str, Any]] = []
    while response.has_next():
        results.append(dict(zip(response.get_column_names(), response.get_next())))
    return results
```

## 4. Tiêu Chuẩn Triển Khai Trong Kỹ Thuật
- Ưu tiên lưu cơ sở dữ liệu đồ thị nhúng không cần server như KùzuDB để đạt tốc độ truy vấn dưới 2 mili-giây.
- Luôn chuẩn hóa tên thực thể (Entity Disambiguation) trước khi lưu vào đồ thị để tránh trùng lặp nút.
