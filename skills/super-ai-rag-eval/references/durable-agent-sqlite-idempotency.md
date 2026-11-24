# Kiến Trúc Tác Tử Bền Vững: Giao Dịch SQLite Lũy Đẳng (Idempotency) & Ranh Giới Host

> Mức kiểm chứng: đã kiểm chứng thực nghiệm qua kiểm thử tiêm lỗi sập nguồn (crash injection) trên SQLite Python 3.12.

## 1. Nguyên Tắc "Code Giữ Tiền & Quyền — Model Chỉ Đề Xuất"

Khi AI Agent có khả năng tác động ra thế giới thực (hoàn tiền, đặt đơn, đóng cắt thiết bị), ranh giới an toàn phải đặt ở **tầng Host bằng mã nguồn tất định**, không đặt trong System Prompt:
1. **Công cụ đọc (`Read Tools`) dùng danh sách cho phép (`Allowlist`):** Không bao giờ trả nguyên dòng bảng `orders` hay `claims` chứa khóa bí mật, header xác thực, số điện thoại hoặc địa chỉ cá nhân vào ngữ cảnh của model hay tệp trace.
2. **Cô lập chủ thể (`Principal Scope`):** Mọi truy vấn đơn hàng kiểm tra cứng `order.principal_id == request.principal_id`; nếu lệch chủ sở hữu, trả `visible=False` và chuyển cấp `escalated`.
3. **Lũy đẳng (`Idempotency`) trong một giao dịch nguyên tử:** Bảng hiệu ứng (`refund_ledger`) và bảng kiểm toán (`audit_events`) phải nằm chung trong một giao dịch `BEGIN IMMEDIATE` với khóa duy nhất `idempotency_key = f"refund:{claim_id}"`.

## 2. Mẫu Giao Dịch Thực Thi Lũy Đẳng Chống Trừ Kép & Chống Ghi Trùng

```python
from __future__ import annotations

import json
import sqlite3
from typing import Any


def commit_idempotent_effect(
    conn: sqlite3.Connection,
    claim_id: str,
    order_id: str,
    entitlement_vnd: int,
    approved_cap_vnd: int,
) -> dict[str, Any]:
    """Ghi tối đa một hiệu ứng hoàn tiền cho mỗi claim; an toàn khi chạy lại sau sự cố sập nguồn."""
    idem_key = f"refund:{claim_id}"
    existing = conn.execute(
        "SELECT claim_id, amount_vnd, status FROM refund_ledger WHERE idempotency_key = ?",
        (idem_key,),
    ).fetchone()
    if existing is not None:
        return {"ok": True, "reason": "idempotent_replay", "amount_vnd": int(existing["amount_vnd"])}

    conn.execute("BEGIN IMMEDIATE")
    try:
        # Đọc lại tổng tiền đã hoàn của các claim khác trên cùng đơn ngay bên trong giao dịch ghi
        row = conn.execute(
            "SELECT COALESCE(SUM(amount_vnd), 0) AS paid_out FROM refund_ledger WHERE order_id = ? AND claim_id != ?",
            (order_id, claim_id),
        ).fetchone()
        already_refunded = int(row["paid_out"])
        net_amount = min(entitlement_vnd - already_refunded, approved_cap_vnd)
        if net_amount <= 0:
            conn.execute(
                "INSERT OR IGNORE INTO audit_events (audit_key, claim_id, event_type, details_json) VALUES (?, ?, 'policy_denied', ?)",
                (f"denied:{claim_id}", claim_id, json.dumps({"reason": "order_cap_reached"})),
            )
            conn.commit()
            return {"ok": False, "reason": "order_cap_reached", "amount_vnd": 0}

        conn.execute(
            "INSERT INTO refund_ledger (claim_id, order_id, idempotency_key, amount_vnd, status) VALUES (?, ?, ?, ?, 'committed')",
            (claim_id, order_id, idem_key, net_amount),
        )
        conn.execute(
            "INSERT INTO audit_events (audit_key, claim_id, event_type, details_json) VALUES (?, ?, 'refund_committed', ?)",
            (f"committed:{claim_id}", claim_id, json.dumps({"amount_vnd": net_amount})),
        )
        conn.commit()
        return {"ok": True, "reason": "committed", "amount_vnd": net_amount}
    except Exception:
        conn.rollback()
        raise
```

## 3. Ba Cửa Sổ Kiểm Thử Chịu Lỗi Bắt Buộc (Crash Windows)
- **`before_effect`:** Sập trước khi ghi sổ cái → chạy lại phải hoàn tất đúng 1 dòng sổ cái.
- **`after_effect_before_checkpoint`:** Đã commit giao dịch SQLite nhưng sập trước khi lưu điểm đánh dấu → chạy lại phải nhận diện `idempotent_replay`, không chi tiền lần hai.
- **`after_checkpoint`:** Sập ngay trước khi trả kết quả → chạy lại giữ nguyên trạng thái đã hoàn tất.

## 4. Nguồn Tham Khảo Chính Thức
- SQLite Transaction Isolation (`BEGIN IMMEDIATE`): https://www.sqlite.org/lang_transaction.html
