# Cẩm Nang Cổng Chuyển Tiếp Nginx & Chứng Chỉ SSL/TLS

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

## 1. Bản Chất Cốt Lõi (Nguyên Lý Feynman)
- **Cổng chuyển tiếp ngược (Reverse Proxy Nginx):** Máy chủ đứng ở tiền tuyến đón nhận toàn bộ kết nối Internet từ bên ngoài, chịu tải nén tệp, giải mã chứng chỉ bảo mật SSL/TLS, rồi chuyển tiếp yêu cầu sạch vào cụm Backend FastAPI bên trong.
- **Ẩn dụ đời sống:** Giống như một bàn lễ tân của tòa nhà cao ốc: khách đến từ bên ngoài phải xuất trình thẻ căn cước tại bàn lễ tân (giải mã mã hóa SSL); sau khi kiểm tra an toàn, nhân viên lễ tân mới dẫn khách vào phòng họp nội bộ.
- **Cân bằng tải (Load Balancing):** Phân chia đều lưu lượng truy cập tới nhiều máy chủ Backend phía sau bằng thuật toán xoay vòng Round-Robin hoặc ít kết nối nhất Least Connections.

## 2. Kiến Trúc Luồng Dữ Liệu An Toàn Nginx
```text
[Khách hàng Internet (HTTPS Cổng 443)]
                  │ (Mã hóa đường truyền TLS 1.3)
                  ▼
         [Máy Chủ Nginx Tiền Tuyến]
      (Giải mã SSL, Nén Gzip, Chặn IP xấu)
                  │ (HTTP Cổng 8000 Mạng Nội Bộ)
                  ▼
         [Cụm Backend FastAPI Nhẹ Gánh]
```

## 3. Tệp Cấu Hình Nginx Chuẩn Sản Xuất (nginx.conf)
```nginx
upstream backend_cluster {
    least_conn; # Phân phối tới máy chủ đang rảnh rỗi nhất
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
    keepalive 32;
}

server {
    listen 80;
    server_name api.vinparking.vn;
    return 301 https://$host$request_uri; # Tự động chuyển hướng sang HTTPS
}

server {
    listen 443 ssl http2;
    server_name api.vinparking.vn;

    ssl_certificate /etc/letsencrypt/live/api.vinparking.vn/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.vinparking.vn/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location / {
        proxy_pass http://backend_cluster;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 4. Tiêu Chuẩn Bảo Mật Hạ Tầng
- Luôn bật giao thức mã hóa hiện đại `TLSv1.2` và `TLSv1.3`, cấm tuyệt đối giao thức cũ `SSLv3` và `TLSv1.0`.
- Thiết lập tự động gia hạn chứng chỉ Let's Encrypt bằng công cụ `certbot renew` định kỳ mỗi 60 ngày.\n
