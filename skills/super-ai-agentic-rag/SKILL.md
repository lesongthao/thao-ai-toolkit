---
name: super-ai-agentic-rag
description: Kỹ thuật phát triển hệ thống AI Agentic, RAG Pipeline và Function Calling cấp sản xuất. Tối ưu ReAct Loop, trích xuất thực thể, Hybrid Search (Dense + Sparse RRF), Vector DB (ChromaDB), và tự động chấm điểm qua Autograder.
---

# 🧠 Super Skill: Agentic AI & Advanced RAG (v2.0)

> **Mục tiêu:** Xây dựng các AI Agent biết suy luận có căn cứ (Grounded Reasoning), tự chủ gọi công cụ ngoài để thao tác dữ liệu thật, không bao giờ bịa đặt thông tin và vượt qua 100% các bài kiểm thử tự động.

---

## 📑 Bảng Định Tuyến References Chuyên Sâu

| Nghiệp vụ Agentic | Tài liệu Reference Nạp Vào | Điểm kỹ thuật mấu chốt |
| :--- | :--- | :--- |
| **Kiến trúc Vòng lặp ReAct** | `references/react-loop-architecture.md` | Chu trình Thought -> Action -> Observation, kiểm soát số bước `max_iterations`, trace logging |
| **Tìm kiếm lai kết hợp Rerank** | `references/hybrid-search-reranking.md` | Phối hợp BM25 (từ khóa chính xác) + Dense Vectors (ngữ nghĩa) bằng Reciprocal Rank Fusion (RRF) |
| **Gọi API LLM & Structured Outputs** | `references/llm-api-orchestration.md` | Temperature, Top-P, ép kiểu JSON Pydantic v2 chuẩn xác không lỗi cú pháp |
| **Workflow Tác Tử & Máy Trạng Thái** | `references/agent-workflows-and-state-machine.md` | Chu trình đa bước, Finite State Machine, trần ngân sách vòng lặp, phối hợp Song Mã |
| **Định Tuyến Ý Định Ngữ Nghĩa** | `references/semantic-intent-routing.md` | Phân loại câu hỏi kết hợp Rule-based Keywords và Cosine Similarity Embeddings |
| **Chấm Điểm Tự Động Autograder** | `references/evaluation-and-autograder.md` | Đo lường Faithfulness, Answer Relevance, Context Precision theo chuẩn VinUni Day 03-04 |
| **Phân Đoạn Semantic Chunking** | `references/semantic-chunking-and-metadata.md` | Tách văn bản theo biến thiên ngữ nghĩa, làm giàu metadata và khử trùng lặp ChromaDB |
| **Biến Đổi Truy Vấn HyDE & Multi-Query** | `references/query-transformation-hyde-multi-query.md` | Sinh câu trả lời giả định HyDE và mở rộng truy vấn đa chiều tăng độ bao phủ Recall |
| **Nén Ngữ Cảnh Context Compression** | `references/context-compression-and-rerank.md` | Cắt gọt 70% câu rườm rà, chống hiện tượng Lost in the Middle, tiết kiệm token LLM |
| **Tự Sửa Sai Self-RAG & CRAG** | `references/self-rag-and-corrective-rag.md` | Đánh giá độ tự tin tài liệu, kích hoạt cơ chế từ chối trả lời Abstention khi thiếu căn cứ |
| **Tác Tử Thị Giác Đa Phương Thức** | `references/multimodal-vision-agents.md` | VLM thị giác, phân tích giao diện UI/Web/App, tọa độ Set-of-Mark SoM |
| **Chuẩn Giao Thức Model Context (MCP)** | `references/mcp-protocol-specification-deepdive.md` | JSON-RPC 2.0, Resources, Prompts, Tools, vận hành kết nối máy chủ qua Stdio & SSE |
| **RAG Đồ Thị Tri Thức GraphRAG** | `references/graph-rag-and-knowledge-graphs.md` | Trích xuất thực thể, quan hệ, phân cụm Leiden, truy vấn lai ghép Cypher + Vector |
| **Căn Chỉnh Mô Hình & Phòng Vệ Bẻ Khóa** | `references/model-alignment-dpo-rlhf.md` | Tối ưu hóa DPO, PPO, Constitutional AI, chống tấn công Prompt Injection |
| **Tác Tử Tự Phản Tư & LATS** | `references/self-correction-and-reflection-agents.md` | Vòng lặp Reflexion, cây tìm kiếm tác tử Language Agent Tree Search, tự sửa mã nguồn |
| **Kiến Trúc Mamba SSM & Hỗn Hợp MoE** | `references/mamba-ssm-and-moe-architectures.md` | Mô hình không gian trạng thái tuyến tính O(N), MoE định tuyến Top-K chuyên gia |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Agentic Invariants)

1. **Nguyên tắc "Verification-First" (Kiểm chứng trước khi báo xong):** Agent không bao giờ được tự tuyên bố hoàn thành nếu chưa chạy lệnh kiểm thử (ví dụ `pytest autograder/...`) và đạt 100% Pass.
2. **Ngăn chặn vòng lặp vô tận (Loop Guard):** Mọi Agent tự trị bắt buộc phải có biến đếm số vòng lặp và ngưỡng chặn cứng (`max_iterations <= 5`).
3. **Phân biệt rạch ròi FAQ và Action:** Câu hỏi kiến thức tĩnh thì trả lời trực tiếp (Zero Tool). Câu hỏi cần dữ liệu thực tế thì bắt buộc phải gọi Tool (Zero Hallucination).
