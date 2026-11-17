# Cẩm Nang Thuật Ngữ AI & Hệ Thống Nhúng (Song Ngữ Anh - Việt & Bản Chất)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Tài liệu đồng hành học tập dành riêng cho Kỹ sư **Lê Sông Thao**  
> Nguyên tắc: Luôn mở ngoặc tiếng Việt và giải thích bằng ví dụ đời sống thực tế dễ hiểu

---

## 1. Thuật Ngữ Trọng Tâm Về AI & LLM (Trí Tuệ Nhân Tạo)

### 1. `LLM (Large Language Model — Mô hình Ngôn ngữ Lớn)`
- **Bản chất:** Là một mạng nơ-ron khổng lồ đã đọc hàng tỷ trang sách trên Internet, nhiệm vụ duy nhất của nó là: **đoán từ tiếp theo có xác suất xuất hiện cao nhất** dựa trên những từ người dùng vừa viết.
- **Ví dụ đời sống:** Giống như một người đọc thuộc lòng thư viện, khi bạn nói "Cơm gà xối..." thì người đó tự động biết từ tiếp theo là "...mỡ".

### 2. `RAG (Retrieval-Augmented Generation — Tìm kiếm Bổ trợ Sinh văn bản)`
- **Bản chất:** LLM không nhớ hết mọi thông tin và dễ nói bừa (ảo giác). RAG giải quyết việc này bằng cách: Khi có câu hỏi $\to$ chạy đi tìm tài liệu chính xác trong kho $\to$ kẹp tài liệu đó vào câu hỏi rồi mới bảo LLM đọc và trả lời.
- **Ví dụ đời sống:** Giống như thi học kỳ dạng "đề mở" — học sinh không cần nhớ vẹt hết 500 trang sách, chỉ cần biết cách mở đúng trang sách chứa đáp án ra để chép và tổng hợp lại.

### 3. `ReAct Loop (Reasoning + Acting — Vòng lặp Suy luận & Hành động)`
- **Bản chất:** Thay vì trả lời ngay, AI tự nói chuyện với chính mình qua 3 bước: **Suy nghĩ (Thought)** $\to$ **Gọi công cụ (Action)** $\to$ **Xem kết quả (Observation)** $\to$ lặp lại đến khi ra đáp án cuối cùng.
- **Ví dụ đời sống:** Giống như một thám tử điều tra: Nghĩ xem manh mối ở đâu $\to$ chạy đi lục hồ sơ $\to$ đọc thấy địa chỉ mới $\to$ lại chạy tiếp đến địa chỉ đó $\to$ cuối cùng bắt được thủ phạm.

### 4. `Hallucination (Ảo giác / Hiện tượng AI Bịa Đặt)`
- **Bản chất:** Khi mô hình AI không có dữ liệu thật trong đầu, do bản năng phải đoán từ tiếp theo nên nó tự bịa ra một câu trả lời nghe rất thuyết phục nhưng thực tế hoàn toàn sai.
- **Cách khắc phục:** Dùng cơ chế **`Abstention (Từ chối trả lời)`** — dặn AI: *"Nếu không thấy tài liệu thì phải dứt khoát nói 'tôi không biết', cấm đoán mò"*.

### 5. `Context Window (Cửa sổ Ngữ cảnh)`
- **Bản chất:** Dung lượng bộ nhớ làm việc tạm thời của AI trong một cuộc trò chuyện. Nếu trò chuyện quá dài vượt qua ngưỡng này, những tin nhắn cũ ở đầu sẽ bị quên lãng.
- **Ví dụ đời sống:** Giống như chiếc bảng đen trên lớp học — viết đầy bảng thì phải xóa bớt góc bảng cũ để có chỗ viết tiếp kiến thức mới.

---

## 2. Thuật Ngữ Trọng Tâm Về Hệ Thống Nhúng & IoT

### 1. `GPIO (General Purpose Input/Output — Chân Vào/Ra Đa Dụng)`
- **Bản chất:** Các chân kim loại nhỏ chìa ra trên vi điều khiển (như ESP32, Arduino) dùng để nhận tín hiệu điện (Input - ví dụ đọc nút bấm) hoặc xuất điện áp (Output - ví dụ bật tắt đèn LED, kích hoạt relay).
- **Lưu ý điện áp:** Arduino Uno dùng logic 5V; ESP32 dùng logic 3.3V (cấp 5V trực tiếp vào chân ESP32 sẽ làm cháy chip).

### 2. `Interrupt / ISR (Interrupt Service Routine — Ngắt Phần Cứng & Hàm Xử Lý Ngắt)`
- **Bản chất:** Thay vì bắt vi điều khiển phải ngồi chờ và kiểm tra liên tục xem nút bấm có được nhấn không (Polling gây tốn pin), ta cài đặt ngắt: Khi có người bấm nút, phần cứng sẽ tự động gõ cửa CPU bắt tạm dừng việc đang làm để xử lý hàm ngắt ngay lập tức trong vài micro-giây.
- **Ví dụ đời sống:** Giống như chuông cửa nhà bạn — bạn cứ thoải mái nấu cơm xem phim, khi nào chuông reo thì chạy ra mở cửa, không cần đứng canh cửa suốt ngày.

### 3. `ADC (Analog to Digital Converter — Bộ Chuyển Đổi Tương Tự Sang Số)`
- **Bản chất:** Tự nhiên xung quanh chúng ta là tín hiệu liên tục (nhiệt độ, ánh sáng, âm thanh). Máy tính chỉ hiểu số 0 và 1. ADC có nhiệm vụ đo mức điện áp tương tự và biến nó thành con số rời rạc (ví dụ: từ 0 đến 1023 trên Arduino, hoặc 0 đến 4095 trên ESP32).
