# Phân biệt các nhóm lỗi

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

- Import: kiểm tra đường dẫn Python đang chạy và package trong interpreter đó.
- Permission/network: ghi thao tác bị chặn; giữ cơ chế phê duyệt của môi trường, không đổi sang bypass để làm test xanh.
- Dữ liệu: ghi ví dụ nhỏ, schema và đơn vị đo; không log video hoặc thông tin cá nhân khi không cần.
- Trạng thái: so sánh trước/sau thao tác và kiểm tra yêu cầu trùng, restart, race condition liên quan.
- Test fail: xác minh test phản ánh yêu cầu; chỉ đổi test nếu yêu cầu/test sai đã được chứng minh.

Giữ bản sửa cục bộ có thể xem diff. Khi cần khôi phục, chỉ đề xuất phạm vi đã biết; bảo toàn thay đổi chưa commit.

Nguồn quy trình: [Superpowers systematic-debugging, MIT](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging).
Bản hướng dẫn này tự viết; không bao gồm các script Bash hay dependencies upstream.
