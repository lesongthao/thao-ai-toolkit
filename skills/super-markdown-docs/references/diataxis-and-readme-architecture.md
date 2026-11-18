# Kiến Trúc Tài Liệu Diátaxis & Mẫu README Đa Lĩnh Vực

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [Diátaxis Framework](https://diataxis.fr/) · [Best-README-Template](https://github.com/othneildrew/Best-README-Template/tree/fc444eb7b04b2e4863f6080b1507a219e95103fa) · [Anthropic doc-coauthoring](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/doc-coauthoring)

---

## 1. Ma Trận 4 Góc Phần Tư Diátaxis — Chấm Dứt Căn Bệnh "Trang Hỗn Độn"

Nguyên nhân số 1 khiến tài liệu dự án khó đọc là nhồi nhét cả hướng dẫn cài đặt, giải thích toán học lẫn bảng tham số API vào chung một mục. Trước khi viết bất kỳ tệp `.md` nào, hãy xếp nó vào đúng 1 trong 4 góc:

| Góc tài liệu | Mục tiêu phục vụ người đọc | Giọng điệu & Cấu trúc chuẩn | Tệp điển hình trong dự án của anh Thao |
| :--- | :--- | :--- | :--- |
| **1. Tutorial** *(Bài học cầm tay chỉ việc)* | Giúp người mới chạy thành công lần đầu tiên trong 5 phút | Tuần tự từng bước chắc chắn chạy được, có đầu ra mẫu để đối chiếu, không lan man lý thuyết sâu | Mục `Quickstart` trong `README.md`, bài hướng dẫn Lab |
| **2. How-To Guide** *(Cẩm nang tác vụ thực tế)* | Giải quyết một bài toán vận hành cụ thể | Đi thẳng vào điều kiện tiên quyết + chuỗi lệnh giải quyết sự cố (ví dụ: nạp OTA, đổi cổng COM, xoay khóa JWT) | `docs/RUNBOOK.md`, `docs/DEPLOY.md` |
| **3. Reference** *(Tài liệu tra cứu chuẩn xác)* | Tra cứu chính xác tên biến, kiểu dữ liệu, chân cắm, mã lỗi | Khô gọn, khách quan, trình bày bằng bảng định danh – kiểu – đơn vị – giới hạn | Bảng biến `.env`, hợp đồng API, bảng chân GPIO ESP32 |
| **4. Explanation** *(Giải thích kiến trúc & đánh đổi)* | Hiểu *tại sao* hệ thống thiết kế như vậy chứ không chọn hướng khác | Có sơ đồ khối luồng dữ liệu, phân tích đánh đổi (*Trade-offs*), giới hạn hệ thống | `docs/ARCHITECTURE.md`, `docs/ADR-*.md`, `docs/eval_card.md` |

---

## 2. Cấu Trúc Chuẩn Vàng Cho `README.md` Cấp Sản Phẩm (7 Khối Bắt Buộc)

Một tệp `README.md` xuất sắc phải giúp người đọc nắm được **Dự án giải quyết bài toán gì trong 10 giây đầu** và **Chạy thử thành công trong 3 phút tiếp theo**:

1. **Định danh & Tuyên ngôn Giá trị 1 câu (*One-Line Value Proposition*):** Tên dự án (`# Tên Dự Án`), huy hiệu trạng thái kiểm thử (nếu có CI) và đúng 1–2 câu nêu rõ đầu vào, cơ chế xử lý và giá trị đầu ra định lượng.
2. **Sơ đồ Kiến trúc Tổng quan (*System Topology*):** 1 khối `mermaid` gọn (`8–12 nút`) thể hiện luồng dữ liệu từ cảm biến / người dùng qua tầng xử lý đến đầu ra.
3. **Điểm nổi bật kỹ thuật (*Key Engineering Highlights*):** 3–5 gạch đầu dòng có con số cụ thể (ví dụ: *"Độ trễ suy luận YOLOv11n INT8 đạt 18 ms trên luồng RTSP 720p"*, không viết chung chung *"Tốc độ cực nhanh"*).
4. **Cấu trúc Thư mục (*Repository Layout*):** Cây thư mục `text` ngắn gọn chỉ liệt kê các nhánh chính (`src/`, `firmware/`, `tests/`, `docs/`) kèm chú thích vai trò 1 dòng.
5. **Khởi chạy nhanh 3 bước (*Reproducible Quickstart*):** Cài đặt môi trường ảo (`uv` / `venv`) → Cấu hình `.env` từ `.env.example` → Lệnh khởi chạy & kết quả in ra màn hình mẫu.
6. **Kiểm chứng & Đánh giá (*Verification & Benchmarks*):** Lệnh chạy `pytest`, `ruff`, kết quả kiểm thử hoặc bảng độ chính xác thực nghiệm.
7. **Giới hạn & An toàn vận hành (*Operational Guardrails*):** Lưu ý điện áp phần cứng (`3.3V` logic), giới hạn dữ liệu hoặc quyền bảo mật.

---

## 3. Biến Thể `README.md` Theo Từng Chuyên Ngành Của Anh Thao

### A. Dự án AI / Agentic RAG / Đánh giá mô hình (`rag`, `eval`)
- Bắt buộc có bảng **Cấu hình Mô hình & Kho Vector** (Tên model sinh văn bản, model nhúng `gemini-embedding-001`, chiến lược chia đoạn *Chunking*, công thức trộn điểm *Hybrid RRF*).
- Bắt buộc ghi rõ cách tái lập kết quả chấm điểm (*Deterministic Seed*, bộ dữ liệu kiểm thử tại `data/eval/`).

### B. Dự án Nhúng / Điện tử Ô tô / IoT (`embedded`, `iot`)
- Bắt buộc có **Bảng Đấu Nối Phần Cứng (*Pinout & Electrical Limits*)** ngay trước mục nạp firmware (Chân vi điều khiển, thiết bị ngoại vi, mức điện áp, trở kéo lên/xuống).
- Tách bạch lệnh biên dịch nạp mạch (`pio run -t upload`) và lệnh chạy kiểm thử mô phỏng trên máy tính (`pio test -e native_test`).

### C. Dự án Thị giác máy tính & Edge AI (`cv`)
- Ghi rõ nguồn luồng hình hỗ trợ (`USB Webcam Index 0`, tệp `.mp4`, hoặc `RTSP URL`), kích thước khung hình chuẩn hóa và định dạng trọng số mô hình (`.pt`, `.onnx`, `.tflite`).
