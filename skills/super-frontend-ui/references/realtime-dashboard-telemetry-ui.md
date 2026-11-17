# Thiết Kế Dashboard Giám Sát Xe & Thiết Bị IoT Thời Gian Thực (Clean Bright UI)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Xây dựng bảng điều khiển trực quan (Dashboard) cho bãi xe thông minh, trạm sạc hoặc telemetry xe điện VinFast: Tươi sáng, phân khối rành mạch, cập nhật dữ liệu mượt mà qua WebSocket mà không bị giật lag trang web.

---

## 1. Cấu Trúc Bố Cục Bảng Điều Khiển (Clean Bright Architecture)

Bố cục 3 tầng khoa học theo gu thiết kế của anh Thao:
1. **Thanh Header (Thống kê tổng quan - KPI Cards):** 4 thẻ số liệu trên cùng: Tổng xe trong bãi, Chỗ trống khả dụng, Nhiệt độ trạm sạc, Trạng thái hệ thống (Online/Offline).
2. **Khu Vực Trung Tâm (Split Screen 2 Cột):**
   - *Cột trái (60%):* Lưới xem trực tiếp camera bãi đỗ xe hoặc bản đồ tọa độ GPS.
   - *Cột phải (40%):* Biểu đồ dao động điện áp/nhiệt độ thời gian thực (Realtime Chart).
3. **Thanh Dưới Cùng (Bảng sự kiện gần nhất - Event Feed):** Danh sách các xe vừa ra/vào kèm biển số, ảnh chụp nhỏ và dấu thời gian.

---

## 2. Mã Mẫu React 19 + Tailwind CSS: Thẻ Trạng Thái Tương Phản Cao

```tsx
import React from "react";

interface StatusCardProps {
  title: string;
  value: string | number;
  unit?: string;
  status: "normal" | "warning" | "critical";
  iconText: string;
}

export const TelemetryCard: React.FC<StatusCardProps> = ({
  title,
  value,
  unit,
  status,
  iconText,
}) => {
  // Bảng ánh xạ màu sắc chuẩn Clean Bright Slate
  const statusStyles = {
    normal: "bg-emerald-50 text-emerald-800 border-emerald-200",
    warning: "bg-amber-50 text-amber-800 border-amber-200",
    critical: "bg-rose-50 text-rose-800 border-rose-200",
  };

  return (
    <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm font-medium text-slate-600">{title}</span>
        <span
          className={`text-xs px-2.5 py-1 rounded-full font-semibold border ${statusStyles[status]}`}
        >
          {iconText}
        </span>
      </div>
      <div className="flex items-baseline gap-1.5">
        <span className="text-3xl font-bold tracking-tight text-slate-900">
          {value}
        </span>
        {unit && <span className="text-sm font-normal text-slate-500">{unit}</span>}
      </div>
    </div>
  );
};
```

---

## 3. Tối Ưu Hóa Cập Nhật Dữ Liệu Thời Gian Thực
1. **Không Re-render toàn bộ trang:** Khi có gói tin WebSocket gửi về từ ESP32, chỉ cập nhật state của đúng thẻ hoặc dòng đồ thị liên quan bằng `React.memo` hoặc tín hiệu cục bộ *(Signals)*.
2. **Đệm khung hình biểu đồ:** Chỉ giữ tối đa 50 điểm đo gần nhất trên biểu đồ để tránh làm đầy bộ nhớ trình duyệt gây đứng máy.
