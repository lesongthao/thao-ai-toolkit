---
name: super-mobile-app
description: Phát triển ứng dụng di động đa nền tảng iOS và Android bằng Expo / React Native và Flutter; quản lý trạng thái, lưu trữ ngoại tuyến (Offline-First) và thông báo đẩy (Push Notifications).
---

# Super Skill: Cross-Platform Mobile App (Ứng Dụng Di Động Đa Nền Tảng)

Bộ kỹ năng phát triển ứng dụng di động cho cả hai hệ điều hành iOS và Android:
- Xây dựng app hiện đại bằng **React Native (Expo SDK 52+)** và **Flutter (Riverpod 3 / Bloc)**.
- Kiến trúc lưu trữ ngoại tuyến (Offline-First): SQLite cục bộ (WatermelonDB / Drift), tự động đồng bộ khi có kết nối mạng.
- Quản lý điều hướng mượt mà: Expo Router, Deeplinking, Safe Area Insets, Dark/Light Mode tự động theo máy.
- Tích hợp tính năng native: Camera, quét mã QR/Barcode, thông báo đẩy (Push Notifications), xác thực sinh trắc học (FaceID / Vân tay).

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi cần viết ứng dụng di động cho người dùng cuối hoặc app điều khiển thiết bị IoT/Nhúng.
- Khi cần thiết kế màn hình mobile, xử lý cử chỉ vuốt chạm (Gestures) và bàn phím ảo (Keyboard Avoiding).
- Khi cần đồng bộ dữ liệu giữa mobile app và hệ thống server backend.
- **Từ khóa kích hoạt:** *"làm app mobile"*, *"react native"*, *"expo"*, *"flutter"*, *"ứng dụng android ios"*, *"offline first"*, *"thông báo đẩy"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Tuân Thủ Safe Area:** Mọi màn hình phải bọc trong `SafeAreaProvider` / `SafeAreaView` để không bị che khuất bởi tai thỏ (Notch) hoặc thanh điều hướng đáy.
2. **Offline-First:** Trải nghiệm người dùng không bao giờ bị đứng hình khi mất mạng; phải hiển thị dữ liệu đã lưu trong cache cục bộ kèm chỉ báo trạng thái kết nối.
3. **Kích Thước Vùng Chạm (Touch Target):** Mọi nút bấm, icon thao tác phải có kích thước tối thiểu `44x44 points` để ngón tay bấm chính xác.

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/cross-platform-mobile-architecture.md` | Hướng dẫn cấu trúc dự án Expo Router, quản lý trạng thái và đồng bộ offline |
