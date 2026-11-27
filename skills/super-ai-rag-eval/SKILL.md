---
name: super-ai-rag-eval
description: "Xây dựng và đánh giá định lượng hệ thống AI Agentic & RAG: LangGraph HITL/SSE, 0-token bypass, ReAct, SQLite Idempotency, Hybrid Search BM25 + RRF, GraphRAG, MCP, hiệu chuẩn LLM Judge (Kappa, Paired Bootstrap) và kinh tế học chi phí."
---

# Kỹ Thuật AI Agentic, RAG & Đánh Giá Định Lượng (`super-ai-rag-eval`)

## 1. Bảng Luật Kiến Trúc Sản Xuất (*Production Agent Invariants*)

| Thành phần | Quy chuẩn bắt buộc |
| :--- | :--- |
| **Tập công cụ & Ngữ cảnh** | Công cụ không chồng lấn; quyền hạn, ngân sách bước và ghi dữ liệu do tầng Host kiểm soát tất định bằng code |
| **Luồng LangGraph HITL** | Lưu checkpoint qua `SQLiteCheckpointer` WAL; ca rủi ro thấp hợp lệ đi **0-token bypass**; LLM lỗi `429/Timeout` chuyển **SOP fallback**; ca `interrupt()` quá hạn chuyển `expired` chờ quản lý, **không tự động duyệt** |
| **Đánh giá & Chống gian lận** | Tách rời `eval_set.jsonl` và `labels.json`; chỉ dùng *LLM Judge* khi `kappa >= 0.6`, `P >= 0.8`, `R >= 0.7`; tuyệt đối không trộn kết quả `mock` (`tokens == 0`) vào báo cáo thật |

## 2. Kiểm Toán Định Lượng 1 Lệnh
Chạy [eval_gate.py](scripts/eval_gate.py) để bắt trùng ID, chặn dòng `mock` và tính Wilson 95% CI, Cohen's Kappa, Paired Bootstrap (0 thư viện ngoài):

```powershell
python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py dataset --input eval/benchmark.csv
python -X utf8 -B skills/super-ai-rag-eval/scripts/eval_gate.py compare --run-a eval/run-1.csv --run-b eval/run-2.csv
```

## Tham khảo theo nhu cầu

- **Kiến trúc Agent & Sản xuất:** [LangGraph HITL, SSE & Unit Economics](references/langgraph-hitl-sse-and-unit-economics.md), [ReAct Loop](references/react-loop-architecture.md), [State Machine Workflows](references/agent-workflows-and-state-machine.md), [Durable SQLite Idempotency](references/durable-agent-sqlite-idempotency.md), [Hybrid Search RRF](references/hybrid-search-reranking.md), [GraphRAG](references/graph-rag-and-knowledge-graphs.md), [Self-RAG & CRAG](references/self-rag-and-corrective-rag.md), [Context Compression](references/context-compression-and-rerank.md), [Semantic Chunking](references/semantic-chunking-and-metadata.md), [HyDE & Multi-Query](references/query-transformation-hyde-multi-query.md), [Semantic Routing](references/semantic-intent-routing.md), [LLM API & Structured Outputs](references/llm-api-orchestration.md), [MCP Protocol](references/mcp-protocol-specification-deepdive.md), [Multimodal Vision Agents](references/multimodal-vision-agents.md), [Reflexion & LATS](references/self-correction-and-reflection-agents.md), [Mamba SSM & MoE](references/mamba-ssm-and-moe-architectures.md), [DPO/RLHF Alignment](references/model-alignment-dpo-rlhf.md).
- **Đánh giá & Giám sát:** [Autograder](references/evaluation-and-autograder.md), [pydantic-evals Offline Harness](references/pydantic-evals-offline-harness.md), [Cohen's Kappa & Rogan-Gladen](references/llm-judge-calibration-and-stats.md), [Bootstrap & pass@k](references/statistical-gates-bootstrap-passk.md), [Anti-Gaming Ratchet](references/anti-gaming-integrity-and-ratchet.md), [OpenTelemetry & Langfuse](references/otel-langfuse-agent-observability.md).
