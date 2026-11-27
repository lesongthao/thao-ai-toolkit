---
name: super-sdlc-devops
description: "Đóng gói, cộng tác PR đa thành viên và vận hành sản xuất: Docker Multi-Stage/Compose, NVIDIA GPU Container, GitHub Actions CI/CD, Trivy, Prometheus/Grafana, k6/Locust, Kubernetes/Helm, OpenSpec, TLA+ và khởi tạo dự án chuẩn."
---

# Đóng Gói, CI/CD & Hạ Tầng Phát Hành (`super-sdlc-devops`)

1. **Khởi tạo khung chuẩn & Vệ sinh Git ngay từ đầu:** Dùng `python -X utf8 -B tools/tk.py init --template <mau> --target <thu_muc> --apply` để tạo sẵn `.gitignore` (chặn `.env`, `.venv/`, `node_modules/`, `out/`, `.vite/`, trọng số mô hình lớn), `.env.example` và cấu trúc kiểm thử; thêm `* text=auto eol=lf` vào `.gitattributes` khi làm việc chéo Windows–Linux.
2. **Kỷ luật nhánh & PR đa thành viên:** Giữ mỗi nhánh/PR tập trung một mục tiêu rõ ràng, không chạm vào tệp ngoài phạm vi phụ trách để tránh xung đột ghép nhánh; chạy `tk.py check --root . --changed` và toàn bộ cổng CI cục bộ trước khi mở PR.
3. **Chọn hạ tầng vừa vặn bài toán:** Tác vụ nhỏ/cục bộ dùng kiểm thử trực tiếp; dịch vụ triển khai thực tế đóng gói bằng Multi-Stage `Dockerfile` chạy quyền người dùng thường (`non-root`) kèm `HEALTHCHECK`; chỉ đưa Kubernetes/Helm hay kiểm chứng hình thức TLA+ vào khi quy mô thực sự đòi hỏi.

## Tham khảo theo nhu cầu

- [OpenSpec Development](references/openspec-specification-driven-development.md)
- [Multi-Stage Dockerfile](references/docker-containerization-multi-stage.md)
- [Docker Compose Stack](references/docker-compose-production-stack.md)
- [NVIDIA GPU Passthrough](references/nvidia-docker-gpu-passthrough.md)
- [GitHub Actions CI/CD](references/ci-cd-github-actions-pipeline.md)
- [Trivy DevSecOps Scan](references/devsecops-trivy-vulnerability-scanning.md)
- [Prometheus & Grafana](references/system-observability-prometheus-grafana.md)
- [Load Testing k6 & Locust](references/load-testing-k6-locust.md)
- [Kubernetes & Helm](references/kubernetes-helm-orchestration.md)
- [Formal Verification TLA+](references/formal-verification-and-tla-plus.md)
