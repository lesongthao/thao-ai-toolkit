# Cẩm Nang Điều Phối Cụm Kubernetes & Đóng Gói Helm Charts

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Hệ thống điều phối Kubernetes (K8s Orchestration):** Nền tảng tự động hóa việc triển khai, mở rộng quy mô (Scaling) và quản lý hàng trăm container ứng dụng trên cụm máy chủ vật lý.
- **Ẩn dụ đời sống:** Docker giống như một chiếc container chở hàng; Kubernetes là toàn bộ cảng biển quốc tế: tự động điều động cần cẩu bốc dỡ, xếp container vào đúng kho bãi, và tự động thay thế ngay một container mới nếu container cũ bị hỏng hóc.
- **Gói ứng dụng Helm (Helm Charts):** Đóng vai trò như trình quản lý gói `apt` hoặc `pip` nhưng dành riêng cho Kubernetes, đóng gói toàn bộ Pods, Services, Ingress và ConfigMaps vào một thư mục có thể cài đặt bằng một câu lệnh `helm install`.

## 2. Kiến Trúc Triển Khai Pod & Tự Động Co Giãn (HPA)
```text
[Internet Người Dùng] ──> [Ingress Controller (Nginx / Traefik)]
                                     │
                                     ▼
                          [K8s Service (ClusterIP)]
                                     │
           ┌─────────────────────────┴─────────────────────────┐
           ▼                                                   ▼
     [Pod 1 (FastAPI)]                                   [Pod 2 (FastAPI)]
   (Tự động nhân bản lên 10 Pods khi tải CPU > 75% nhờ Horizontal Pod Autoscaler)
```

## 3. Mẫu Khai Báo Deployment & Service Chuẩn K8s (YAML)
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: edge-ai-backend
  labels:
    app: edge-ai
spec:
  replicas: 3
  selector:
    matchLabels:
      app: edge-ai
  template:
    metadata:
      labels:
        app: edge-ai
    spec:
      containers:
      - name: api-server
        image: thao-registry.vn/ai-backend:v2.0
        ports:
        - containerPort: 8000
        resources:
          limits:
            cpu: "2"
            memory: "4Gi"
          requests:
            cpu: "500m"
            memory: "1Gi"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 15
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: edge-ai-service
spec:
  type: ClusterIP
  selector:
    app: edge-ai
  ports:
  - port: 80
    targetPort: 8000
```

## 4. Tiêu Chuẩn Vận Hành
- Bắt buộc khai báo cả hai đầu dò: `livenessProbe` (kiểm tra sống để khởi động lại) và `readinessProbe` (kiểm tra sẵn sàng để điều hướng lưu lượng).
- Luôn đặt giới hạn tài nguyên `resources.limits` để ngăn chặn một tiến trình rò rỉ bộ nhớ làm sập toàn bộ nút máy chủ (Node).\n
