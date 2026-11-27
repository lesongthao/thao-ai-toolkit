# Cẩm Nang Tự Động Hóa CI/CD Với GitHub Actions

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Tích hợp và Triển khai liên tục (CI/CD - Continuous Integration / Continuous Deployment):** Đường ống tự động kiểm tra cú pháp, chạy unit test, quét mã độc và đóng gói phần mềm mỗi khi kỹ sư đẩy code (`git push`) lên máy chủ Git.
- **Ẩn dụ đời sống:** Giống như dây chuyền kiểm định xe hơi tự động: mỗi khi lắp ráp xong một bộ phận, xe chạy qua trạm đo phanh, trạm xịt nước thử kín và trạm đo khí thải; nếu có bất kỳ trạm nào báo lỗi (đèn đỏ), dây chuyền lập tức dừng lại, không cho phép xe xuất xưởng.

## 2. Đường Ống 4 Giai Đoạn Chuẩn Mực (CI/CD Pipeline)
```text
[Git Push / Pull Request]
           │
           ▼
[Giai đoạn 1: Lint & Format (Ruff / Flake8 / Black)]
           │
           ▼
[Giai đoạn 2: Unit Tests & Coverage (pytest -v --cov)]
           │
           ▼
[Giai đoạn 3: Quét bảo mật Security Scan (Trivy / Bandit)]
           │
           ▼
[Giai đoạn 4: Đóng gói Docker & Đẩy lên Registry (Docker Buildx)]
```

## 3. Mẫu Cấu Hình Workflow Chuẩn (.github/workflows/ci-cd.yml)
```yaml
name: Production CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test-and-build:
    runs-on: ubuntu-latest
    steps:
    - name: Checkout mã nguồn
      uses: actions/checkout@v4

    - name: Thiết lập môi trường Python 3.12
      uses: actions/setup-python@v5
      with:
        python-version: '3.12'
        cache: 'pip'

    - name: Cài đặt thư viện phụ thuộc
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov ruff

    - name: Kiểm tra phong cách mã nguồn (Linting)
      run: ruff check .

    - name: Thực thi bộ kiểm thử đơn vị tự động
      run: python -m pytest tests/ -v --cov=. --cov-fail-under=80

    - name: Đăng nhập Docker Hub an toàn
      if: github.ref == 'refs/heads/main'
      uses: docker/login-action@v3
      with:
        username: ${{ secrets.DOCKERHUB_USERNAME }}
        password: ${{ secrets.DOCKERHUB_TOKEN }}

    - name: Đóng gói và đẩy Docker Image
      if: github.ref == 'refs/heads/main'
      uses: docker/build-push-action@v5
      with:
        context: .
        push: true
        tags: ${{ secrets.DOCKERHUB_USERNAME }}/thao-ai-toolkit:latest
```

## 4. Tiêu Chuẩn Nghiệm Thu Đường Ống
- Bắt buộc kiểm tra độ bao phủ mã nguồn (`--cov-fail-under=80`), từ chối trộn mã nguồn vào nhánh `main` nếu test coverage dưới 80%.
- Không bao giờ lưu cứng thông tin tài khoản đăng nhập; toàn bộ mã bí mật phải nạp qua `secrets.DOCKERHUB_TOKEN`.\n
