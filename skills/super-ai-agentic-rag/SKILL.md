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
| **Cơ sở dữ liệu Vector & RAG** | `references/vector-database-chroma.md` | Chunking văn bản thông minh (Semantic Chunking), Vector Embedding, lọc Metadata |
| **Tìm kiếm lai kết hợp Rerank** | `references/hybrid-search-reranking.md` | Phối hợp BM25 (từ khóa chính xác) + Dense Vectors (ngữ nghĩa) bằng Reciprocal Rank Fusion (RRF) |
| **Bảo vệ an toàn khi gọi Tool** | `references/tool-calling-guardrails.md` | Kiểm định JSON Schema nghiêm ngặt, tự sửa khi LLM sinh sai tham số, cơ chế Fallback |

---

## 🛡️ Bộ Quy Tắc Bất Biến (Agentic Invariants)

1. **Nguyên tắc "Verification-First" (Kiểm chứng trước khi báo xong):** Agent không bao giờ được tự tuyên bố hoàn thành nếu chưa chạy lệnh kiểm thử (ví dụ `pytest autograder/...`) và đạt 100% Pass.
2. **Ngăn chặn vòng lặp vô tận (Loop Guard):** Mọi Agent tự trị bắt buộc phải có biến đếm số vòng lặp và ngưỡng chặn cứng (`max_iterations <= 5`).
3. **Phân biệt rạch ròi FAQ và Action:** Câu hỏi kiến thức tĩnh thì trả lời trực tiếp (Zero Tool). Câu hỏi cần dữ liệu thực tế thì bắt buộc phải gọi Tool (Zero Hallucination).
