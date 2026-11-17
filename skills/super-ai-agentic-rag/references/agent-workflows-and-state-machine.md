# Kiến Trúc Workflow Tác Tử Đa Bước & Máy Trạng Thái Hữu Hạn (State Machine)

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> **Mục tiêu:** Xây dựng luồng thực thi *(Workflow)* nhiều bước cho AI Agent có kiểm soát trạng thái, chống lặp vô tận *(Infinite Loop)* và chuyển giao nhiệm vụ mượt mà giữa các tác tử chuyên biệt.

---

## 1. Bản Chất Của AI Workflow So Với Prompt Đơn Lẻ (Theo Feynman)

- **Prompt đơn lẻ (Single Prompt):** Giống như nhờ một người thợ làm trọn gói một ngôi nhà trong một buổi sáng. Họ sẽ làm ẩu, quên chi tiết và dễ mắc sai lầm nghiêm trọng.
- **Workflow tác tử (Agent Workflow):** Giống như dây chuyền sản xuất xe hơi VinFast. Mỗi công đoạn do một chuyên viên phụ trách:
  1. *Công đoạn 1 (Lập kế hoạch):* Đọc yêu cầu và vạch ra các bước cần làm.
  2. *Công đoạn 2 (Thực thi chuyên môn):* Viết code hoặc chạy công cụ đo lường.
  3. *Công đoạn 3 (Kiểm tra chất lượng - QA Gate):* Chạy test tự động để nghiệm thu. Nếu lỗi thì gửi ngược về công đoạn 2 để sửa.
  4. *Công đoạn 4 (Bàn giao):* Xuất kết quả cuối cùng.

---

## 2. Mô Hình Máy Trạng Thái Hữu Hạn (Finite State Machine - FSM)

Đoạn mã mẫu triển khai máy trạng thái đơn giản, kiểm soát tối đa 5 vòng lặp:

```python
"""Mô hình máy trạng thái hữu hạn cho tác tử tự sửa lỗi an toàn."""

from enum import Enum
from typing import Any, Dict, Optional


class AgentState(str, Enum):
    """Các trạng thái vòng đời của một tác tử."""

    PLANNING = "PLANNING"        # Lập kế hoạch
    EXECUTING = "EXECUTING"      # Thực thi công việc
    VERIFYING = "VERIFYING"      # Kiểm tra kết quả qua Unit Test
    FAILED = "FAILED"            # Thất bại, cần can thiệp
    COMPLETED = "COMPLETED"      # Hoàn thành xuất sắc


class RobustAgentWorkflow:
    """Điều phối luồng công việc tự phục hồi với trần ngân sách vòng lặp."""

    def __init__(self, max_retries: int = 3) -> None:
        self.state: AgentState = AgentState.PLANNING
        self.retry_count: int = 0
        self.max_retries: int = max_retries
        self.context: Dict[str, Any] = {}

    def step(self, action_result: Optional[bool] = None) -> AgentState:
        """Chuyển đổi trạng thái dựa trên kết quả kiểm tra thực tế.

        Args:
            action_result: Kết quả kiểm thử (True = Pass, False = Fail).

        Returns:
            AgentState: Trạng thái tiếp theo của máy trạng thái.
        """
        if self.state == AgentState.PLANNING:
            # Lập kế hoạch xong thì chuyển sang thực thi
            self.state = AgentState.EXECUTING
            return self.state

        if self.state == AgentState.EXECUTING:
            # Thực thi xong thì bắt buộc chuyển sang bước kiểm tra chất lượng
            self.state = AgentState.VERIFYING
            return self.state

        if self.state == AgentState.VERIFYING:
            if action_result is True:
                self.state = AgentState.COMPLETED
            else:
                self.retry_count += 1
                if self.retry_count >= self.max_retries:
                    self.state = AgentState.FAILED
                else:
                    self.state = AgentState.EXECUTING
            return self.state

        return self.state
```

---

## 3. Các Mô Hình Phối Hợp Đa Agent (Multi-Agent Patterns)

1. **Bộ Đôi Song Mã (Coder & Reviewer):**
   - Agent A (Codex `gpt-6.1-sol`): Viết thuật toán và sinh mã nguồn.
   - Agent B (Antigravity `gemini-3.8-flash`): Đóng vai người kiểm định độc lập, chạy test và dò lỗi bảo mật.
2. **Cơ chế Handoff qua tệp văn bản (`docs/handover.md`):**
   - Tuyệt đối không dùng bộ nhớ RAM tạm bợ để bàn giao việc lớn. Mọi quyết định kiến trúc, tiêu chí nghiệm thu và mã lỗi đều được ghi lại vào tệp Markdown để cả hai bên cùng đọc hiểu.
