# 10 Mô Hình Tư Duy Feynman Cốt Lõi Cho Kỹ Sư AI Thực Chiến

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Giúp kỹ sư nắm bắt bản chất các khái niệm AI trừu tượng bằng trực giác đời thường, không học vẹt công thức toán học, tự tin giải thích và làm chủ công nghệ khi phỏng vấn tại VinFast.

---

## 1. Bản Chất 10 Khái Niệm AI Cốt Lõi (Mental Models)

1. **`Gradient Descent (Hạ độ dốc)` $\rightarrow$ "Người leo núi mù đi xuống thung lũng":**
   - Người leo núi bị bịt mắt giữa trời sương mù, chỉ có đôi bàn chân cảm nhận độ dốc mặt đất. Cứ mỗi bước chân, anh ta thăm dò xem hướng nào dốc xuống thấp nhất thì bước theo hướng đó. Đi mãi rồi cũng sẽ xuống tới đáy thung lũng *(Điểm tối ưu cực tiểu - Global Minimum)*!
2. **`Attention Mechanism (Cơ chế chú ý)` $\rightarrow$ "Chiếc đèn pin rọi điểm trong căn phòng tối":**
   - Khi đọc một câu dài 100 chữ, bộ não con người không nhìn toàn bộ 100 chữ cùng lúc với độ tập trung như nhau. Khi đọc từ *"Ngân hàng"*, đèn pin lập tức rọi vào các từ *"tiền gửi"*, *"lãi suất"* gần đó để hiểu nghĩa, thay vì nhìn sang từ *"bờ sông"*.
3. **`Vector Embedding (Tọa độ ngữ nghĩa)` $\rightarrow$ "Bản đồ GPS định vị ý nghĩa":**
   - Giống như tọa độ địa lý (Vĩ độ, Kinh độ) trên Google Maps. Hai địa điểm gần nhau như "Hà Nội" và "Hải Phòng" có tọa độ gần nhau. Tương tự, hai từ "xe hơi" và "ô tô" có vector nằm sát sạt nhau trong không gian đa chiều!
4. **`RAG (Retrieval-Augmented Generation)` $\rightarrow$ "Kỳ thi được mở sách giáo khoa":**
   - Nếu bắt AI tự trả lời dựa trên trí nhớ có sẵn $\rightarrow$ Thi đóng sách, dễ bịa lung tung.
   - Khi có RAG $\rightarrow$ AI được phát tài liệu tham khảo trước khi trả lời. Nó tra đúng trang sách rồi mới chép ra $\rightarrow$ Có thêm căn cứ nhưng vẫn có thể sai; cần kiểm nguồn và nội dung.
5. **`Overfitting (Học vẹt)` $\rightarrow$ "Học sinh chỉ nhớ đáp án đề cương cũ":**
   - Học sinh học thuộc lòng câu 1 đáp án A, câu 2 đáp án B. Vào phòng thi thầy giáo chỉ cần đổi số là cắn bút khóc ròng vì không hiểu bản chất!
6. **`ReAct (Reason + Act)` $\rightarrow$ "Người thám tử điều tra hiện trường":**
   - Không vội vàng kết luận. Thám tử bước vào: Quan sát hiện trường (Observation) $\rightarrow$ Suy ngẫm giả thuyết (Thought) $\rightarrow$ Lấy kính lúp soi dấu vân tay (Action) $\rightarrow$ Thu được bằng chứng mới rồi mới đưa ra phán quyết.
7. **`Quantization (Lượng tử hóa INT8)` $\rightarrow$ "Làm tròn số tiền khi đi chợ":**
   - Thay vì nói một mớ rau giá 12.345,67 đồng (số thực 32-bit cồng kềnh), ta làm tròn thành 12 nghìn đồng (số nguyên 8-bit gọn nhẹ). Tính toán nhanh hơn gấp 4 lần mà sai số hầu như không đáng kể!
8. **`Cross-Encoder Reranker` $\rightarrow$ "Vòng phỏng vấn trực tiếp với Giám đốc":**
   - Vòng 1 lọc hồ sơ (BM25 + Vector) chọn nhanh 20 ứng viên sáng giá.
   - Vòng 2 Reranker ngồi đối thoại cặn kẽ từng câu chữ để xếp hạng ai là người xuất sắc nhất!
9. **`Token & Context Window` $\rightarrow$ "Trí nhớ ngắn hạn của con người":**
   - Giống như một cái bảng viết phấn. Viết đầy bảng thì phải xóa bớt phần đầu để viết tiếp. Token chính là từng viên phấn viết nên chữ.
10. **`Fine-Tuning` $\rightarrow$ "Bác sĩ nội trú học chuyên khoa tim mạch":**
    - Đã có nền tảng y học vững vàng, chỉ cần rèn giũa các ca bệnh thực tế chuyên biệt để trở thành chuyên gia đầu ngành.
