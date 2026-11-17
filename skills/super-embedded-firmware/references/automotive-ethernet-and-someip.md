# Mạng Ethernet Ô Tô (100BASE-T1) & Giao Thức Dịch Vụ SOME/IP

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Nắm vững mạng Ethernet trên ô tô hiện đại (VinFast VF8/VF9) truyền dữ liệu camera và cảm biến tốc độ cao $100\text{Mbps} - 1\text{Gbps}$ trên 1 cặp dây xoắn đôi duy nhất và giao thức SOME/IP *(Scalable service-Oriented MiddlewarE over IP)*.

---

## 1. Bản Chất Của Automotive Ethernet So Với Cáp Mạng Văn Phòng (Theo Feynman)

- **Cáp mạng máy tính văn phòng (Cat5e/Cat6):** Dùng 4 cặp dây đồng (8 lõi dây), đầu nối RJ45 bằng nhựa mỏng manh. Nếu gắn lên xe ô tô, độ rung lắc của động cơ và nhiệt độ $85^\circ\text{C}$ sẽ làm gãy đầu bấm chỉ sau vài tuần!
- **Automotive Ethernet (Chuẩn 100BASE-T1 / 1000BASE-T1 IEEE 802.3bw):**
  - Chỉ dùng duy nhất **1 cặp dây xoắn đôi không bọc kim *(Single Twisted Pair - 2 sợi)*** $\rightarrow$ Giảm 50% trọng lượng dây trên xe!
  - Sử dụng phương pháp điều chế biên độ xung 3 mức (PAM3) và kỹ thuật khử tiếng vọng *(Echo Cancellation)* để truyền và nhận đồng thời full-duplex trên 2 sợi dây này.

---

## 2. Giao Thức SOME/IP: Mô Hình Hướng Dịch Vụ Trên Xe Hơi

Thay vì phát tín hiệu định kỳ tốn băng thông như CAN Bus, SOME/IP hoạt động theo mô hình **Khách - Chủ *(Client - Server)*** hoặc **Đăng ký - Xuất bản *(Publish - Subscribe)***:

```text
[Hộp Camera ADAS: Service Provider]
       │
       ├─ (Đăng ký dịch vụ: SOME/IP-SD) ───> "Tôi có dịch vụ cung cấp tọa độ vật cản"
       │
[Hộp Phanh Khẩn Cấp: Service Consumer]
       │
       └─ (Đăng ký nhận sự kiện Eventgroup) ─> "Khi nào có vật cản gần < 2m thì báo tôi!"
```

### Cấu Trúc Khung Gói Tin SOME/IP Header (16 Bytes)
```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|       Message ID (Service ID: 16 bit + Method/Event ID: 16 bit) |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                          Length (32 bit)                      |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|       Request ID (Client ID: 16 bit + Session ID: 16 bit)     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
| Protocol Ver  | Interface Ver | Message Type  |  Return Code  |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                          Payload                              |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

---

## 3. Quy Chuẩn Đồng Bộ Thời Gian Thực (TSN - Time-Sensitive Networking)
Trong hệ thống xe tự hành, dữ liệu phanh xe phải được ưu tiên chạy trước video ca nhạc. Chuẩn **IEEE 802.1Qbv (Time-Aware Shaper)** phân chia các khe thời gian *(Time Slots)* bảo vệ, đảm bảo gói tin phanh khẩn cấp luôn đến đích trong vòng $< 100\mu\text{s}$ không bao giờ bị nghẽn!
