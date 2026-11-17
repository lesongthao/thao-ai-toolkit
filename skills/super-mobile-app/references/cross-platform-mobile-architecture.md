# Kiến Trúc Ứng Dụng Di Động Đa Nền Tảng (Expo & React Native)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [expo/expo](https://github.com/expo/expo) · [jsuarezruiz/mobile-dev-mcp-server](https://github.com/jsuarezruiz/mobile-dev-mcp-server)  
> Mục tiêu: Phát triển ứng dụng iOS/Android nhanh chóng, mượt mà và ổn định

## 1. Cấu Trúc Thư Mục Dự Án Expo Router
```text
my-mobile-app/
├── app/                         # Điều hướng dựa trên cây thư mục (File-based Routing)
│   ├── (auth)/                  # Nhóm màn hình chưa đăng nhập (Login, Register)
│   ├── (tabs)/                  # Màn hình chính có thanh Tab Bar ở đáy
│   │   ├── index.tsx            # Trang chủ (Dashboard)
│   │   ├── scan.tsx             # Quét mã QR / Camera
│   │   └── profile.tsx          # Trang cá nhân & Cài đặt
│   └── _layout.tsx              # Root layout quản lý Theme và Auth Provider
├── components/                  # Các UI component dùng chung (Button, Card, Input)
├── hooks/                       # Custom hooks (useNetworkStatus, useDebounce)
├── services/                    # Tầng gọi API Backend (Axios/Ky)
└── store/                       # Quản lý State toàn cục (Zustand)
```

## 2. Xử Lý Bàn Phím Ảo & Safe Area Tránh Lỗi Phổ Biến
- **Tránh bị bàn phím che mất nút bấm:** Luôn sử dụng `KeyboardAvoidingView` với cấu hình:
  ```tsx
  <KeyboardAvoidingView 
    behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    style={{ flex: 1 }}
  >
    <ScrollView contentContainerStyle={{ flexGrow: 1 }}>
      {/* Nội dung form nhập liệu */}
    </ScrollView>
  </KeyboardAvoidingView>
  ```
- **Xác thực sinh trắc học nhanh (FaceID / Fingerprint):** Dùng thư viện `expo-local-authentication` kiểm tra phần cứng thiết bị trước khi yêu cầu quét vân tay.

## 3. Checklist Tối Ưu Hiệu Năng Mobile (60 FPS)
1. **Danh sách dài (Infinite List):** Tuyệt đối không dùng `ScrollView.map()`; bắt buộc dùng `FlashList` (Shopify) hoặc `FlatList` có thuộc tính `removeClippedSubviews={true}`.
2. **Hình ảnh tối ưu:** Dùng component `Image` của Expo (`expo-image`) để tự động cache ảnh vào bộ nhớ đĩa, chống giật lag khi cuộn trang.
