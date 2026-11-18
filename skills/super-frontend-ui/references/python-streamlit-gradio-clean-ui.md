# Chuẩn Hóa Giao Diện Python AI Nhanh (Streamlit, Gradio 5 & NiceGUI) Sáng Đẹp

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Impeccable Design](https://github.com/pbakaus/impeccable/tree/d41d9860b0094dcb68030657da63461212835aaa) · Phong cách thiết kế Clean Bright Slate cho dự án AI Thực Chiến

---

## 1. Xóa Bỏ Diện Mạo "Bản Nháp Sinh Viên" Khi Dùng Streamlit & Gradio

Trong các bài Lab AI, RAG, OCR hóa đơn hoặc giám sát cảm biến cổng COM nhanh bằng Python, **Streamlit** và **Gradio** giúp dựng giao diện cực nhanh nhưng mặc định thường bị: lề trên quá rộng, nút bấm đỏ san hô lệch tông, và cả trang bị mờ nháy (*Full-page Rerun*) mỗi giây khi cập nhật biểu đồ.

Áp dụng ngay **3 bước lột xác** sau đây để ứng dụng Python trông sắc sảo như Web thương mại:

---

## 2. Cấu Hình `.streamlit/config.toml` Chuẩn "Clean Bright Tech Blue"

Tạo tệp `.streamlit/config.toml` ở gốc dự án để áp đặt bảng màu sạch, tương phản cao ngay từ tầng khung:

```toml
[theme]
base = "light"
primaryColor = "#2563eb"              # Tech Blue dứt khoát cho nút bấm chính
backgroundColor = "#f8fafc"           # Nền trang Slate-50 dịu mắt
secondaryBackgroundColor = "#ffffff"  # Thanh bên & hộp nhập liệu trắng tinh
textColor = "#0f172a"                 # Chữ Slate-900 sắc nét
font = "sans serif"

[server]
headless = true

[browser]
gatherUsageStats = false
```

---

## 3. Mẫu Bố Cục Streamlit Hiện Đại Có Cập Nhật Cục Bộ `@st.fragment` (0 Nháy Trang!)

Từ Streamlit `1.37+`, tuyệt đối **không dùng vòng lặp `while True: time.sleep(1); st.rerun()`** làm nháy trắng toàn bộ giao diện. Hãy cô lập phần cảm biến/biểu đồ cập nhật liên tục bằng `@st.fragment(run_every="1s")`:

```python
"""Mẫu bảng điều khiển AI / Telemetry bằng Streamlit chuẩn Clean Bright."""

from __future__ import annotations

from datetime import datetime
import streamlit as st


def setup_page() -> None:
    """Thiết lập bố cục rộng và tinh chỉnh khoảng đệm đầu trang gọn gàng."""
    st.set_page_config(
        page_title="Trung Tâm Giám Sát & Đánh Giá AI",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1360px; }
        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 14px 18px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetricValue"] { font-variant-numeric: tabular-nums; font-weight: 700; }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.fragment(run_every="2s")
def render_live_kpi_strip() -> None:
    """Chỉ làm tươi dải 4 thẻ chỉ số mỗi 2 giây mà không làm nháy khung hội thoại bên dưới."""
    col1, col2, col3, col4 = st.columns(4)
    now_str = datetime.now().strftime("%H:%M:%S")
    col1.metric("Độ chính xác tập kiểm thử", "94.2%", "+3.8% so với v1")
    col2.metric("Độ trễ suy luận P95", "185 ms", "-42 ms", delta_color="inverse")
    col3.metric("Điện áp khối Pin BMS", "51.40 V", "Ổn định")
    col4.metric("Nhịp đồng bộ gần nhất", now_str, "Trực tuyến")
```

---

## 4. Quy Chuẩn Cho Gradio 5 (`gr.Blocks`) Khi Demo Mô Hình Thị Giác & Giọng Nói Tiếng Việt

1. **Dùng `gr.Blocks(theme=gr.themes.Soft(primary_hue="blue", neutral_hue="slate"))`** thay cho `gr.Interface` đơn điệu để chủ động chia 2 cột rõ ràng (*Cột trái: Đầu vào + Tham số thu gọn trong `gr.Accordion`* | *Cột phải: Kết quả + Bảng độ tin cậy*).
2. **Luôn cung cấp `gr.Examples` bấm chạy ngay 1 chạm:** Đặt sẵn 2–3 mẫu dữ liệu sạch trong `data/sample/` để người chấm bài hoặc khách hàng bấm thử thấy kết quả ngay trong 2 giây mà không phải tự đi tìm tệp tải lên.
3. **Hiển thị thời gian xử lý thực tế:** Đính kèm nhãn nhỏ `Thời gian xử lý: 210 ms · Thiết bị: CPU INT8` ngay dưới kết quả để tăng độ tin cậy kỹ thuật.
