---
name: thao-context-harness
description: "Quản lý ngữ cảnh, lập đặc tả, chẩn đoán lỗi 4 bước, tối ưu token bằng bản đồ AST Repo-Map và bộ nhớ SQLite FTS5 xuyên phiên; dùng cho tác vụ nhiều bước, gỡ bug khó, bàn giao phiên và tiết kiệm token đọc mã."
---

# Điều Phối Ngữ Cảnh, Kế Hoạch & Gỡ Lỗi (`thao-context-harness`)

## 1. Quy trình tiết kiệm token & giữ ngữ cảnh
1. **Lập bản đồ trước khi đọc mù (tiết kiệm 70–90% token):** Với dự án chưa quen hoặc nhiều tệp, chạy `repo_map` (qua MCP `toolkit-memory` hoặc CLI `tools/repo_map.py`) để lấy khung class/hàm kèm số dòng trước khi gọi `read_file`. Cần xem 1 hàm cụ thể thì dùng chế độ `symbol`.
2. **Đọc & ghi nhớ quyết định xuyên phiên:** Đầu phiên kiểm tra ghi chú dự án bằng `memory_search`; khi chốt xong quyết định kiến trúc, sửa được lỗi hiểm hoặc biết bẫy môi trường mới, gọi `memory_save` (tuyệt đối không lưu API key/bí mật).
3. **Đặc tả trước khi sửa nhiều bước:** Ghi rõ người dùng, đầu vào, đầu ra, phạm vi tệp và lệnh kiểm chứng theo [mẫu đặc tả nghiệm thu](references/acceptance.md).
4. **Chẩn đoán lỗi 4 bước (không đoán mò):** Xác định bước tái hiện → kiểm tra đúng interpreter/môi trường → đặt 1 giả thuyết kiểm chứng được → sửa tối thiểu và chạy test hồi quy theo [quy trình điều tra lỗi](references/diagnosis.md) và [động cơ chẩn đoán 4 bước](references/error-diagnosis-engine.md).
5. **Kỷ luật ngắt vòng & bàn giao:** Sửa 2 lần không tạo thêm bằng chứng thì dừng để rà lại dữ liệu thật; chỉ báo hoàn tất sau khi chạy lệnh kiểm chứng cuối cùng. Xem [bàn giao phiên](references/handover.md).

## Tham khảo theo nhu cầu

- [Quy chuẩn đầu ra trực diện](references/adhd-output-discipline.md)
- [Quản lý ngân sách ngữ cảnh & lượt chạy](references/context-budget-tracker.md)
- [Dừng sửa và bàn giao an toàn](references/checkpoint-resume.md)
- [Mẫu đặc tả nghiệm thu](references/acceptance.md)
- [Quy trình điều tra lỗi môi trường và trạng thái](references/diagnosis.md)
- [Quy trình chẩn đoán lỗi 4 bước](references/error-diagnosis-engine.md)
- [Mẫu bàn giao công việc](references/handover.md)
