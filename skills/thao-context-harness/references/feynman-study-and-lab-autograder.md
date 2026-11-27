# Mô Hình Học Sâu 5 Góc Nhìn (Feynman) & Chinh Phục Autograder Lab

> Nguồn tham chiếu: mô hình 10 chặng học tập trong `docs/ARCHITECTURE.md` (cấu trúc giảng dạy 5 góc nhìn).

## 1. Khi anh Thao yêu cầu giải thích kiến thức mới hoặc xây bài giảng
Kích hoạt cấu trúc **5 góc nhìn tuần tự** (đã chứng minh hiệu quả từ dự án `thao-ai-academy`):
1. **Ẩn dụ đời sống (*Feynman Analogy*):** Quy khái niệm trừu tượng (Embedding, RAG, ReAct, Conformal, Markov...) về hình ảnh thực tế quen thuộc trước khi đưa công thức.
2. **Sơ đồ luồng 4 bước:** Vẽ `flowchart` tối đa 6–8 nút thấy ngay dữ liệu đi từ đâu → qua bước nào → ra kết quả gì.
3. **Giải mã thuật ngữ song ngữ:** Luôn mở ngoặc tiếng Việt bên cạnh từ khóa tiếng Anh ngay lần xuất hiện đầu tiên.
4. **Điểm bẫy & Câu hỏi tự kiểm:** Chỉ ra 2–3 nhầm lẫn kinh điển (ví dụ: nhầm `Precision` với `Calibration`, nhầm `JSON Schema` với `Prompt`) kèm tình huống kiểm tra nhanh.
5. **Thẻ ghi nhớ cô đọng:** Chốt lại trong 3 dòng điều cốt lõi cần nhớ khi đem đi code thật.

## 2. Kỷ Luật Làm Bài Lab & Kiểm Định Autograder (`1_Lab_Day/`)
- **Bảo vệ ranh giới chấm tự động (*Autograder Contract*):** Không tự ý đổi tên hàm công khai, tên cột CSV (`id`, `type`, `source`, `pass`, `tokens`) hoặc cấu trúc tệp mà bộ đề quy định (như `TEAMS.md`, `eval/benchmark.csv`, `codebase/agent.py`).
- **Tách rạch ròi bài chạy thật với `--fake` / `mock`:** Không nộp `run-mock.csv` hay số liệu khi `tokens == 0` vào báo cáo đánh giá chính thức; dùng công cụ `eval_gate.py` trong kỹ năng `super-ai-rag-eval` để tự kiểm trước khi chấm điểm.
- **Đóng gói nộp bài:** Luôn chạy `tk.py check --root . --changed` kiểm tra rò rỉ `.env`, lỗi Markdown/Mermaid và xác nhận không đưa dữ liệu thô nặng lên Git.
