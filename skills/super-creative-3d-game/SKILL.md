---
name: super-creative-3d-game
description: "Thiết kế & nâng cấp Game 3D / Trải nghiệm tương tác WebGL2 (Three.js): chống đồ họa thô như đồ chơi, GLSL Shader, PBR & Canvas Texture không asset ngoài, Game Feel/Combat/Âm thanh Web Audio ngũ cung, tách lõi sáng tạo giữ nguyên Test Contract, HUD Flexbox chống chồng lấn 1280x640, Playwright Visual QA & đóng gói phát hành."
---

# Kỹ Thuật Đồ Họa 3D, Game Feel & Kiến Trúc Sáng Tạo (`super-creative-3d-game`)

Áp dụng kỹ năng này ngay từ đầu khi xây dựng hoặc nâng cấp game 3D (Three.js / WebGL2), mô phỏng tương tác, hoặc bài toán sáng tạo có ràng buộc kiểm thử tự động (*Test Contract*).

## Quy Trình 2 Lượt Chống Đồ Họa "Đồ Chơi" (*Two-Pass Craft Loop*)

1. **Lượt 1 — Định Hướng Mỹ Thuật & Cô Lập Lõi (*Art Direction & Core Isolation*):**
   - Chốt bảng màu tương phản **Nóng – Lạnh** (*Warm vs. Cool Contrast*): nền môi trường dùng tông lạnh sâu, mục tiêu/nhân vật/vùng an toàn dùng tông nóng rực phát sáng để tự dẫn hướng mắt.
   - Cấm dựng nhân vật và vật thể bằng khối hộp/trụ đơn màu; dùng hình khối hữu cơ (`LatheGeometry`, `CatmullRomCurve3`, `TubeGeometry`) kèm vân bề mặt sinh bằng Canvas 2D (`CanvasTexture`).
   - Cô lập rạch ròi `src/core/` (thuần toán học, tất định, tuân thủ Test Contract) khỏi `src/browser/` (đồ họa, thanh máu, chiến đấu, âm thanh, **Bí Kíp Sandbox** — tự tắt hoàn toàn khi chạy headless, soak hoặc `?bench=1`).
2. **Lượt 2 — Kiểm Toán Thị Giác & Phát Hành (*Visual QA & Release Hygiene*):**
   - Chạy Playwright ở cả hai khung hình **`1280×720`** và **`1280×640`** (tính phần Taskbar Windows), kiểm tra va chạm khung hình chữ nhật (*Bounding-Box Overlap*) đạt `0` cặp HUD đè nhau.
   - Mở ảnh chụp thật bằng công cụ đọc ảnh để tự phản biện độ tương phản, không bỏ qua chi tiết thừa.
   - Chạy công cụ quét mã tự động trước khi bàn giao:

```powershell
python -X utf8 -B skills/super-creative-3d-game/scripts/game_craft_audit.py --root <duong_dan_du_an>
```

## Bản Đồ Tài Liệu Chuyên Sâu

- **Tạo hình hữu cơ, Texture 0 KB asset ngoài & Shader:** Đọc [Nghệ Thuật 3D Thủ Công & GLSL Shader](references/procedural-3d-art-and-shaders.md).
- **Cảm giác đánh sướng tay, Thanh máu 3D & Âm thanh Web Audio:** Đọc [Game Feel, Chiến Đấu & Âm Thanh Tổng Hợp](references/game-feel-audio-and-combat-juice.md).
- **Kiến trúc sáng tạo tách lõi, HUD Flexbox 1280×640 & Bí Kíp `F9`:** Đọc [Tách Lõi Sáng Tạo, HUD Chống Chồng Lấn & Sandbox](references/creative-sandbox-and-hud-ergonomics.md).
- **Playwright đa khung hình, Đóng gói Zip/Video & Kiểm tra GitHub Public:** Đọc [Kiểm Thử Trực Quan & Chuẩn Đóng Gói Phát Hành](references/playwright-visual-overlap-and-release.md).
- **Công cụ quét tự động mã nguồn & vệ sinh game:** Chạy `scripts/game_craft_audit.py`.
