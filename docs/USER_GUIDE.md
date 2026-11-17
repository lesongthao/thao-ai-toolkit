# Hướng dẫn 0.2.0
1. Chạy doctor, audit, unittest theo README.
2. Chọn core và gói đúng với dự án; preview sync trước --apply.
3. Mở phiên mới nếu agent chưa thấy skill.

## Học tập
Dùng agent_exchange --profile profiles/learn.json.
Nêu trình độ, chủ đề và sản phẩm nhỏ. Sau giải thích, tự sửa một phần code hoặc diễn đạt lại.
Ghi bài học thực tế vào memory/lessons/; tệp chỉ hữu ích khi được đọc lại.

## Công việc
Dùng profiles/default.json hoặc bỏ --profile. Ghi hành vi, phạm vi và lệnh kiểm tra.
Kiểm tệp thực tế và lỗi còn lại thay vì chỉ đọc kết luận AI.

## Tự động hóa
Xem [CLI](CLI-GUIDE.md). Task/checks có quyền của tiến trình hiện tại, phải được người vận hành kiểm tra.
Không chạy nhiệm vụ tải từ nguồn lạ. Không cho hai bên sửa cùng tệp.

## Mở rộng
ingest_skill.py chỉ tạo reference từ nội dung được cung cấp, không tự nghiên cứu nguồn.
Thêm nguồn, phiên bản, điều kiện chạy và test trước khi nâng mức kiểm chứng.
Không thêm framework chỉ vì reference nhắc tới.
