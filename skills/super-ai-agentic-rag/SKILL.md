---
name: super-ai-agentic-rag
description: "Xây dựng hệ thống AI Agentic & RAG: vòng lặp ReAct, State Machine, giao dịch SQLite lũy đẳng (Idempotency), Hybrid Search BM25 + Dense RRF, ChromaDB, GraphRAG, Self-RAG, Structured Outputs, giao thức MCP và phòng vệ Prompt Injection."
---
# super-ai-agentic-rag

- Số tiền, quyền hạn và hiệu ứng ghi dữ liệu do code tầng Host kiểm soát; model chỉ đề xuất, không tự cấp quyền.
- Giới hạn bước lặp và ngân sách ngữ cảnh theo nhiệm vụ cụ thể, không áp cứng một con số cho mọi bài toán.
- Kiểm tra đảo phủ định, nguồn trống và đối chiếu sổ cái thực tế; với kiểm định thống kê & cổng CI chuyên sâu thì phối hợp cùng `super-ai-eval-observability`.

## Tham khảo theo nhu cầu

- [Kiến Trúc Workflow Tác Tử Đa Bước & Máy Trạng Thái Hữu Hạn (State Machine)](references/agent-workflows-and-state-machine.md)
- [Nén Ngữ Cảnh (Context Compression) & Tái Xếp Hạng Bằng Reranker](references/context-compression-and-rerank.md)
- [Kiến Trúc Tác Tử Bền Vững: Giao Dịch SQLite Lũy Đẳng (Idempotency) & Ranh Giới Host](references/durable-agent-sqlite-idempotency.md)
- [Đánh Giá Câu Trả Lời Theo Bằng Chứng & Quy Tắc Chấm Nghiệp Vụ](references/evaluation-and-autograder.md)
- [Cẩm Nang RAG Đồ Thị Tri Thức (GraphRAG & Knowledge Graphs)](references/graph-rag-and-knowledge-graphs.md)
- [Kỹ Thuật Hybrid Search RRF & Context Engineering (Agentic RAG)](references/hybrid-search-reranking.md)
- [Gọi API LLM Đa Nhà Cung Cấp & Xuất Dữ Liệu Có Cấu Trúc (Structured Outputs)](references/llm-api-orchestration.md)
- [Cẩm Nang Kiến Trúc AI Thế Hệ Mới: Mamba SSM & Hỗn Hợp MoE](references/mamba-ssm-and-moe-architectures.md)
- [Cẩm Nang Chuẩn Giao Thức Ngữ Cảnh Mô Hình (Model Context Protocol - MCP)](references/mcp-protocol-specification-deepdive.md)
- [Cẩm Nang Căn Chỉnh Mô Hình & Phòng Vệ Bẻ Khóa (DPO, RLHF & Alignment)](references/model-alignment-dpo-rlhf.md)
- [Cẩm Nang Tác Tử Thị Giác Đa Phương Thức (Multimodal Vision Agents)](references/multimodal-vision-agents.md)
- [Biến Đổi Truy Vấn Nâng Cao: Kỹ Thuật HyDE & Multi-Query Expansion](references/query-transformation-hyde-multi-query.md)
- [Kiến Trúc Vòng Lặp ReAct Tự Chủ & Đánh Giá Chất Lượng Agent](references/react-loop-architecture.md)
- [Cẩm Nang Tác Tử Tự Phản Tư & Sửa Lỗi (Reflexion & LATS Agents)](references/self-correction-and-reflection-agents.md)
- [Kiến Trúc Tự Phục Hồi & Tự Sửa Sai (Self-RAG & Corrective RAG - CRAG)](references/self-rag-and-corrective-rag.md)
- [Phân Đoạn Văn Bản Theo Ngữ Nghĩa (Semantic Chunking) & Làm Giàu Metadata](references/semantic-chunking-and-metadata.md)
- [Định Tuyến Ý Định Ngữ Nghĩa (Semantic Intent Routing)](references/semantic-intent-routing.md)
