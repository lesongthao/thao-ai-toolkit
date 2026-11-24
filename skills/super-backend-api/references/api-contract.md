# Ghi chú cho web giám sát

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

Định nghĩa rõ alert_id, camera_id, event_type, severity, evidence_ref và timestamp có timezone.
Các trường do máy chủ tạo như actor, role, confirmed_at không lấy nguyên từ client.
Quyết định cách xử lý cảnh báo trùng, luồng camera mất kết nối và tác vụ chậm.

Lưu trữ phải có cách tái tạo schema và tệp khai báo dependencies theo phiên bản đã kiểm tra.
Tách mã kiểm thử khỏi credentials và dịch vụ live. Chỉ kiểm tra tích hợp live khi nhiệm vụ yêu cầu và tài nguyên đã được cấp.
OpenAPI và /docs mô tả hợp đồng, không tự chứng minh quyền được thực thi đúng.

Nguồn: [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/), [Pydantic settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/), [OWASP Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).
