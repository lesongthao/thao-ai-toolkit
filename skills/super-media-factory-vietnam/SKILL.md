---
name: super-media-factory-vietnam
description: Nhận diện chữ tiếng Việt có dấu qua ảnh quét VietOCR, tạo giọng đọc thuyết minh tự nhiên bằng VieNeu-TTS, hỗ trợ sản xuất video demo đồ án.
---

# Super Skill: Media Factory & Vietnamese AI Toolkit

Bộ kỹ năng ứng dụng AI vào truyền thông số và đa phương tiện tiếng Việt. Hỗ trợ quét chữ hóa đơn/chứng từ tiếng Việt, sinh giọng nói AI tự nhiên cho video thuyết minh đồ án và tự động tạo phụ đề.

## 1. Khi Nào Kích Hoạt Kỹ Năng Này?
- Khi cần quét chữ tiếng Việt từ ảnh chụp tài liệu, hóa đơn, bằng cấp (OCR tiếng Việt).
- Khi cần tạo file âm thanh giọng đọc tiếng Việt chuẩn ngữ điệu để làm video demo đồ án.
- Khi cần dịch thuật và bản địa hóa nội dung công nghệ sang tiếng Việt.
- **Từ khóa kích hoạt:** *"quét chữ tiếng việt"*, *"vietocr"*, *"giọng đọc ai"*, *"vieneu-tts"*, *"làm video demo"*, *"thuyết minh đồ án"*.

## 2. Các Quy Tắc Cốt Lõi (Invariants)
1. **Chuẩn Hóa Unicode NFC:** Toàn bộ văn bản tiếng Việt sau khi quét hoặc trước khi tổng hợp giọng nói phải được chuẩn hóa về định dạng Unicode dựng sẵn (NFC).
2. **Khớp Dấu Thanh Điệu:** Đảm bảo chính xác dấu thanh hỏi, ngã, ngắt nhịp dấu câu để giọng đọc AI không bị giật hoặc sai nghĩa.
3. **Bảo Mật Ảnh Quét:** Không lưu trữ hình ảnh chứa thông tin nhạy cảm (CCCD, số tài khoản cá nhân) vào kho dữ liệu công khai.

## 3. Tài Liệu Tham Chiếu Sâu (Progressive References)
| File Tham Chiếu | Nội Dung Chi Tiết |
|:---|:---|
| `references/vietocr-vieneu-tts.md` | Hướng dẫn tích hợp VietOCR nhận diện chữ và tạo giọng đọc 48kHz bằng VieNeu-TTS |
