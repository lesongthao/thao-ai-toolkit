---
name: super-ai-eval-observability
description: "Đánh giá định lượng AI Agent, hiệu chuẩn giám khảo LLM (Cohen's Kappa, Rogan-Gladen), kiểm định Paired Bootstrap, pass@k / pass^k, cổng chặn CI (Slice & Anti-Gaming Ratchet Gate) và giám sát OpenTelemetry / Langfuse."
---
# super-ai-eval-observability

- Tách biệt tuyệt đối tệp câu hỏi kiểm thử (`eval_set.jsonl`) và tệp nhãn đáp án (`labels.json`); không đặt nhãn inline cạnh đầu vào.
- Tiền tệ, phê duyệt, quyền truy cập và hiệu ứng cơ sở dữ liệu bắt buộc chấm bằng mã nguồn tất định (Code Grader), không giao cho LLM judge.
- Chỉ đưa LLM judge vào hệ thống sau khi vượt ngưỡng hiệu chuẩn định lượng trên tập nhãn chuẩn của người ($\kappa \ge 0.6$, $P \ge 0.8$, $R \ge 0.7$, $\kappa$ không xác định coi là trượt).
- Mọi cổng chặn phát hành (CI Gate) phải kiểm tra tính toàn vẹn báo cáo (chống NaN, xóa/nhân bản dòng, tráo hạt giống, nới lỏng ngưỡng theo quy tắc bánh cóc một chiều) trước khi so sánh chỉ số.

## Tham khảo theo nhu cầu

- [Thiết Kế Bộ Khung Đánh Giá Ngoại Tuyến Bằng pydantic-evals & Code Graders](references/pydantic-evals-offline-harness.md)
- [Hiệu Chuẩn Giám Khảo LLM: Ma Trận Nhầm Lẫn, Cohen's Kappa & Rogan-Gladen](references/llm-judge-calibration-and-stats.md)
- [Kiểm Định Thống Kê: Paired Bootstrap CI, Ước Lượng pass@k / pass^k & Slice Gate](references/statistical-gates-bootstrap-passk.md)
- [Chống Gian Lận Đánh Giá (Anti-Gaming Integrity) & Cơ Chế Bánh Cóc Ratchet](references/anti-gaming-integrity-and-ratchet.md)
- [Giám Sát Tác Tử Sản Xuất Với OpenTelemetry GenAI & Langfuse / Arize Phoenix](references/otel-langfuse-agent-observability.md)
