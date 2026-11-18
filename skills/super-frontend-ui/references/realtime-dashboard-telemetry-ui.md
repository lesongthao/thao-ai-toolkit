# Thiết Kế HMI/SCADA & Dashboard Telemetry Thời Gian Thực (Chuẩn ANSI/ISA-101)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: Chuẩn công nghiệp `ANSI/ISA-101` (High-Performance HMI) · [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) · [React Managing State](https://react.dev/learn/managing-state)

---

## 1. Bốn Nguyên Lý Vàng Của Chuẩn Công Nghiệp `ANSI/ISA-101` Cho IoT / BMS / Ô Tô

Các bảng điều khiển tự chế thường mắc bệnh **"Cây thông Noel"** (chỗ nào cũng nhấp nháy xanh đỏ rực rỡ, đồng hồ kim tròn khổng lồ chiếm nửa màn hình) khiến kỹ sư trực ca bị lóa mắt và bỏ sót cảnh báo thật. Chuẩn **High-Performance HMI (ISA-101)** giải quyết triệt để bằng 4 quy tắc:

1. **Màu sắc chỉ dành cho Bất thường (*Color as an Exception*):** Khi hệ thống chạy bình thường, đường ống, biểu đồ và thông số giữ tông xám đá trung tính (`slate-700` trên nền `slate-50`), chỉ đính một huy hiệu nhỏ `ỔN ĐỊNH`. Khi vượt ngưỡng cảnh báo hoặc mất kết nối, viền và huy hiệu mới bật sáng màu **Vàng Amber** hoặc **Đỏ Rose** — mắt người nhận ra điểm sự cố trong `0.5 giây`!
2. **Không bao giờ để con số đứng cô độc (*Contextualized Telemetry*):** Một con số `43.8 °C` đứng trơ trọi không cho biết nó đang an toàn hay sắp cháy. Luôn đi kèm **3 thông tin ngữ cảnh**: Dải an toàn cho phép (*Safe Envelope*: `15–45 °C`), Thanh vị trí tương đối so với ngưỡng cắt, và Đường xu hướng ngắn 50 điểm gần nhất (*Sparkline*).
3. **Kép hóa tín hiệu cảnh báo (*Shape + Text Redundancy*):** Tuyệt đối không chỉ đổi màu xanh/đỏ (vì ~8% nam giới mù màu đỏ-lục và màn hình ngoài nắng dễ lóa). Mọi cảnh báo bắt buộc có **Nhãn chữ + Biểu tượng hình học khác nhau**: `[OK]` (tròn), `[CẢNH BÁO]` (tam giác), `[KHẨN CẤP]` (bát giác/chấm than).
4. **Hiển thị Độ tươi dữ liệu (*Telemetry Freshness & Stale Detection*):** Nếu ESP32 đứt mạng MQTT từ 30 giây trước mà màn hình vẫn hiện `3.85 V` như thật thì cực kỳ nguy hiểm! Mọi thẻ cảm biến phải đếm tuổi gói tin (`last_seen_sec`): quá `5 giây` đổi sang nhãn `DỮ LIỆU CŨ (12s trước)` và làm mờ nhẹ giá trị.

---

## 2. Mẫu Component React + Tailwind: Thẻ Cảm Biến Chuẩn `ISA-101` Có Thanh Dải An Toàn

```tsx
import React from "react";

interface IsaTelemetryCardProps {
  label: string;
  deviceId: string;
  value: number;
  unit: string;
  minSafe: number;
  maxSafe: number;
  ageSeconds: number;
}

export const IsaTelemetryCard: React.FC<IsaTelemetryCardProps> = ({
  label,
  deviceId,
  value,
  unit,
  minSafe,
  maxSafe,
  ageSeconds,
}) => {
  const isStale = ageSeconds > 10;
  const isCritical = value < minSafe || value > maxSafe;
  const span = Math.max(maxSafe - minSafe, 0.001);
  const ratio = Math.min(100, Math.max(0, ((value - minSafe) / span) * 100));

  const badge = isStale
    ? { text: `MẤT TÍN HIỆU (${ageSeconds}s)`, cls: "bg-slate-200 text-slate-800 border-slate-400" }
    : isCritical
      ? { text: "VƯỢT NGƯỠNG", cls: "bg-rose-50 text-rose-800 border-rose-300" }
      : { text: "BÌNH THƯỜNG", cls: "bg-emerald-50 text-emerald-800 border-emerald-200" };

  return (
    <section
      aria-label={`${label} thiết bị ${deviceId}`}
      className={`bg-white rounded-xl p-4 border shadow-sm ${
        isCritical && !isStale ? "border-rose-400 ring-1 ring-rose-200" : "border-slate-200"
      }`}
    >
      <div className="flex items-center justify-between gap-2 mb-2">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">{label}</h3>
          <p className="text-xs font-mono text-slate-600">{deviceId}</p>
        </div>
        <span className={`text-xs px-2.5 py-0.5 rounded-md font-semibold border ${badge.cls}`}>
          {badge.text}
        </span>
      </div>

      <div className={`flex items-baseline gap-1.5 my-2 ${isStale ? "opacity-50" : ""}`}>
        <span className="text-3xl font-bold tracking-tight tabular-nums text-slate-900">
          {value.toFixed(2)}
        </span>
        <span className="text-sm font-medium text-slate-600">{unit}</span>
      </div>

      {/* Thanh vị trí trong dải vận hành an toàn (Safe Operating Envelope) */}
      <div className="mt-3">
        <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden border border-slate-200">
          <div
            className={`h-full transition-transform duration-150 ${
              isCritical ? "bg-rose-600" : "bg-slate-600"
            }`}
            style={{ width: `${ratio}%` }}
          />
        </div>
        <div className="flex justify-between text-xs tabular-nums text-slate-600 mt-1">
          <span>Ngưỡng dưới: {minSafe}{unit}</span>
          <span>Ngưỡng trên: {maxSafe}{unit}</span>
        </div>
      </div>
    </section>
  );
};
```

---

## 3. Khóa Liên Động 2 Bước (*2-Step Safety Interlock*) Cho Lệnh Điều Khiển Phần Cứng

Với các nút tác động vật lý (Đóng/cắt rơ-le trạm sạc, Reset vi điều khiển, Kích hoạt cập nhật OTA):
1. **Không bao giờ gửi lệnh ngay ở cú nhấp chuột đầu tiên:** Bấm nút hành động phải mở hộp thoại xác nhận nêu rõ mã thiết bị đích và hệ quả vật lý.
2. **Khóa chống bấm đúp (*Idempotent Pending Lock*):** Ngay khi gửi lệnh HTTP/MQTT, khóa nút (`disabled`), hiển thị vòng quay *"Đang chờ thiết bị phản hồi ACK…"* và **chỉ báo thành công khi nhận được bản tin xác nhận thực sự từ thiết bị biên**, không báo thành công giả ngay lúc mới đẩy vào hàng đợi!
3. **Chống tràn bộ nhớ trình duyệt khi treo máy 24/7:** Mảng điểm biểu đồ thời gian thực bắt buộc cắt đuôi cố định (*Ring Buffer*, ví dụ giữ `120 điểm` gần nhất) và gộp gói tin WebSocket tần số cao (`50Hz`) về nhịp vẽ màn hình `4–10 lần/giây` (`100ms–250ms`).
