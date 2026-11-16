# Quản Trị Ngân Sách Token & Cắt Bỏ Nhật Ký Rác (Context Budget Tracker)

> **Mục tiêu:** Kiểm soát lượng token tiêu thụ trong các phiên làm việc dài hạn với AI, tự động nén log terminal và loại bỏ thông tin rác để giữ mô hình luôn ở trạng thái tỉnh táo, thông minh nhất.

---

## 1. Bản Chất Phình Ngữ Cảnh (Context Bloat) (Theo Feynman)

- **Khi hội thoại quá dài:** Mỗi lần gửi tin nhắn, toàn bộ lịch sử trò chuyện (bao gồm cả hàng nghìn dòng log cài đặt `pip install` rác rưởi) đều bị gửi ngược lại lên máy chủ AI.
- **Hậu quả:**
  1. Hết sạch hạn ngạch quota trong chớp mắt.
  2. Mô hình AI bị "hoa mắt chóng mặt" *(Attention Degradation)*, bắt đầu quên mất các yêu cầu ban đầu và sinh code lặp lại ngớ ngẩn.

---

## 2. Mã Mẫu Python: Bộ Nén Vết Lỗi & Log Terminal Rác

Cắt gọt 1000 dòng log rác chỉ giữ lại 10 dòng quan trọng nhất:

```python
"""Module nén log terminal và theo dõi ngân sách token cho AI Agent."""

import re
from typing import List


class TerminalLogCompressor:
    """Loại bỏ các dòng thông báo tiến trình phần trăm vô nghĩa khỏi log."""

    @staticmethod
    def compress_trace(raw_log: str, max_lines: int = 25) -> str:
        """Thu gọn nhật ký lỗi để tiết kiệm token gửi cho AI.

        Args:
            raw_log: Nội dung log thô từ console/terminal.
            max_lines: Số dòng tối đa giữ lại.

        Returns:
            str: Đoạn log đã được lọc sạch rác.
        """
        lines = raw_log.splitlines()
        clean_lines: List[str] = []

        for line in lines:
            # Loại bỏ các dòng thanh tiến trình download [=====>    ]
            if re.search(r"(\[=+>*\s*\]|\d+%\s*\|)", line):
                continue
            # Loại bỏ các dòng cảnh báo không nghiêm trọng
            if "DeprecationWarning:" in line or "UserWarning:" in line:
                continue
            clean_lines.append(line)

        if len(clean_lines) > max_lines:
            # Giữ lại 5 dòng đầu (khởi động) và 20 dòng cuối (vết lỗi thực sự)
            summary = clean_lines[:5] + [f"\n... [Đã cắt bỏ {len(clean_lines) - max_lines} dòng rác] ...\n"] + clean_lines[-20:]
            return "\n".join(summary)

        return "\n".join(clean_lines)
```

---

## 3. Quy Tắc Tái Thiết Lập Phiên (Compact Slash Command)
Khi phiên làm việc vượt quá 20 lượt trao đổi, luôn chủ động khuyến nghị anh Thao sử dụng lệnh `/compact` hoặc tạo tệp bàn giao tóm tắt để giải phóng bộ nhớ cho AI.
