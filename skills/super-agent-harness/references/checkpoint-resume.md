# Cơ Chế Điểm Kiểm Tra Git (Git Checkpoint) & Tự Động Rollback Sau 3 Lần Thử Sai

> **Mục tiêu:** Ngăn chặn việc AI "sửa bừa bãi" làm nát mã nguồn dự án: Tự động lưu trạng thái Git an toàn trước khi thay đổi, và lập tức khôi phục (Rollback) nếu sau 3 lần sửa mà unit tests vẫn không vượt qua.

---

## 1. Bản Chất Quy Tắc "Ba Lần Là Dừng" (Rule of Three) (Theo Feynman)

- **AI khi bị hoảng loạn (Hallucination Spiral):** Khi gặp lỗi cú pháp hoặc test thất bại, AI thường có xu hướng sửa lung tung: sửa file A không được thì nhảy sang sửa file B, sửa file B hỏng thì sửa file C. Kết quả là toàn bộ dự án bị hỏng bét!
- **Giải pháp Feynman:** Giống như một **trò chơi điện tử có nút Save Game (Lưu điểm kiểm tra)**:
  - Trước khi bước vào cửa ải nguy hiểm $\rightarrow$ Bấm nút "Save game".
  - Nếu thử đi thử lại 3 lần mà vẫn bị rơi xuống vực $\rightarrow$ Lập tức bấm nút "Load game" quay về điểm an toàn ban đầu và ngồi bình tĩnh vẽ lại bản đồ, không được cắm đầu chạy tiếp!

---

## 2. Mã Mẫu Python: Bộ Điều Khiển Checkpoint Bằng Lệnh Git

```python
"""Module quản lý điểm kiểm tra an toàn và khôi phục mã nguồn tự động."""

import subprocess
from typing import Optional


class GitCheckpointManager:
    """Tự động lưu và khôi phục trạng thái code bằng Git Stash hoặc Commit tạm."""

    def __init__(self, repo_path: str = ".") -> None:
        self.repo_path = repo_path
        self.checkpoint_branch: Optional[str] = None
        self.consecutive_failures = 0

    def create_safety_checkpoint(self, tag: str = "before_ai_patch") -> bool:
        """Tạo commit kiểm tra an toàn trước khi cho phép AI sửa file."""
        try:
            subprocess.run(["git", "add", "."], cwd=self.repo_path, check=True, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", f"checkpoint: {tag}"],
                cwd=self.repo_path,
                check=False,
                capture_output=True,
            )
            self.consecutive_failures = 0
            return True
        except Exception as e:
            print(f"Lỗi tạo checkpoint: {e}")
            return False

    def record_test_result(self, passed: bool) -> bool:
        """Ghi nhận kết quả chạy test và quyết định có cần Rollback không.

        Returns:
            bool: True nếu trạng thái an toàn, False nếu bị ép buộc dừng và rollback.
        """
        if passed:
            self.consecutive_failures = 0
            return True

        self.consecutive_failures += 1
        if self.consecutive_failures >= 3:
            print("!!! ĐÃ THỬ SAI 3 LẦN LIÊN TIẾP - KÍCH HOẠT ROLLBACK KHẨN CẤP !!!")
            self.rollback_to_last_checkpoint()
            return False

        return True

    def rollback_to_last_checkpoint(self) -> None:
        """Khôi phục toàn bộ mã nguồn về điểm sạch trước đó."""
        subprocess.run(["git", "reset", "--hard", "HEAD"], cwd=self.repo_path, check=True)
        subprocess.run(["git", "clean", "-fd"], cwd=self.repo_path, check=True)
```

---

## 3. Quy Tắc Bất Biến Cho Kỹ Sư
- Khi xảy ra Rollback, AI bắt buộc phải xuất thông báo rõ ràng cho anh Thao: *"Em đã thử 3 phương án sửa nhưng test vẫn không đạt. Em đã hoàn tác lại code sạch để không làm hỏng bài của anh. Nguyên nhân cốt lõi là..."*.
