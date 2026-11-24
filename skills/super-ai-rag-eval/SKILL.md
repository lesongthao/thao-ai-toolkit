---
name: super-ai-rag-eval
description: "Xây dựng và đánh giá định lượng hệ thống AI Agentic & RAG: vòng lặp ReAct, State Machine, SQLite Idempotency, Hybrid Search BM25 + RRF, GraphRAG, Self-RAG, MCP, hiệu chuẩn LLM Judge (Cohen's Kappa, Paired Bootstrap, pass@k), Anti-Gaming CI Gate và OpenTelemetry/Langfuse."
---

# Kỹ Thuật AI Agentic, RAG & Đánh Giá Định Lượng (`super-ai-rag-eval`)

1. Quyền hạn, tiền tệ và hiệu ứng ghi dữ liệu do tầng Host kiểm soát tất định bằng mã nguồn; model chỉ đề xuất và chạy trong giới hạn bước/ngân sách phù hợp bài toán.
2. Tách biệt tuyệt đối tệp câu hỏi (`eval_set.jsonl`) và tệp nhãn (`labels.json`); chỉ dùng *LLM Judge (Giám khảo LLM)* sau khi hiệu chuẩn định lượng trên tập chuẩn (`kappa >= 0.6`, `P >= 0.8`, `R >= 0.7`).
3. Mọi cổng phát hành phải kiểm tra tính toàn vẹn dữ liệu trước khi so sánh chỉ số (`Paired Bootstrap`, `pass@k`, bánh cóc chống nới ngưỡng).

## Tham khảo theo nhu cầu

- **Kiến trúc Agent & RAG:** [ReAct Loop](references/react-loop-architecture.md), [State Machine Workflows](references/agent-workflows-and-state-machine.md), [Durable SQLite Idempotency](references/durable-agent-sqlite-idempotency.md), [Hybrid Search RRF](references/hybrid-search-reranking.md), [GraphRAG](references/graph-rag-and-knowledge-graphs.md), [Self-RAG & CRAG](references/self-rag-and-corrective-rag.md), [Context Compression](references/context-compression-and-rerank.md), [Semantic Chunking](references/semantic-chunking-and-metadata.md), [HyDE & Multi-Query](references/query-transformation-hyde-multi-query.md), [Semantic Routing](references/semantic-intent-routing.md), [LLM API & Structured Outputs](references/llm-api-orchestration.md), [MCP Protocol](references/mcp-protocol-specification-deepdive.md), [Multimodal Vision Agents](references/multimodal-vision-agents.md), [Reflexion & LATS](references/self-correction-and-reflection-agents.md), [Mamba SSM & MoE](references/mamba-ssm-and-moe-architectures.md), [DPO/RLHF Alignment](references/model-alignment-dpo-rlhf.md).
- **Đánh giá & Giám sát:** [Autograder](references/evaluation-and-autograder.md), [pydantic-evals Offline Harness](references/pydantic-evals-offline-harness.md), [Cohen's Kappa & Rogan-Gladen](references/llm-judge-calibration-and-stats.md), [Bootstrap & pass@k](references/statistical-gates-bootstrap-passk.md), [Anti-Gaming Ratchet](references/anti-gaming-integrity-and-ratchet.md), [OpenTelemetry & Langfuse](references/otel-langfuse-agent-observability.md).
