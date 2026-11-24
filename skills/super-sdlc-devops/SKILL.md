---
name: super-sdlc-devops
description: "Đóng gói và vận hành phần mềm chuẩn sản xuất: Docker Multi-Stage/Compose, NVIDIA GPU Container, GitHub Actions CI/CD, quét bảo mật Trivy, Prometheus/Grafana, k6/Locust, Kubernetes/Helm, OpenSpec, TLA+ và khởi tạo khung dự án chuẩn."
---

# Đóng Gói, CI/CD & Hạ Tầng Phát Hành (`super-sdlc-devops`)

1. Khởi tạo dự án mới nhanh gọn bằng `python -X utf8 -B tools/init_project.py --template <mau> --target <thu_muc> --apply` để có sẵn `.gitignore`, `.env.example`, cấu trúc mã và kiểm thử.
2. Chọn mức quy trình theo độ lớn thực tế: sửa nhỏ chạy check nhanh; hệ thống nhiều dịch vụ mới cần Docker Compose, CI/CD, giám sát và kiểm thử tải. Không ép buộc Kubernetes hay TLA+ cho tác vụ nhỏ.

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
