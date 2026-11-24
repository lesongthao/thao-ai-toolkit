# Quản Trị Cơ Sở Dữ Liệu PostgreSQL & Hàng Đợi Redis BullMQ

> Mức kiểm chứng: tài liệu tham khảo, chưa nghiệm thu trên môi trường đích. Kiểm nguồn, phiên bản và ví dụ trước khi dùng.

> Nguồn tham chiếu: [prisma/prisma](https://github.com/prisma/prisma) · [supabase/supabase](https://github.com/supabase/supabase) · [OptimalBits/bull](https://github.com/OptimalBits/bull)  
> Mục tiêu: Đảm bảo dữ liệu toàn vẹn, bảo mật nhiều lớp và xử lý tác vụ nền ổn định

## 1. Mẫu Schema Prisma Chuẩn Mực Có Hỗ Trợ Enum & Quan Hệ
```prisma
datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

enum Role {
  USER
  ADMIN
  OPERATOR
}

model User {
  id        String   @id @default(uuid())
  email     String   @unique
  fullName  String   @map("full_name")
  role      Role     @default(USER)
  createdAt DateTime @default(now()) @map("created_at")
  updatedAt DateTime @updatedAt @map("updated_at")

  orders    Order[]

  @@index([email])
  @@map("users")
}

model Order {
  id         String   @id @default(uuid())
  userId     String   @map("user_id")
  totalAmount BigInt  @map("total_amount")
  status     String   @default("PENDING")
  createdAt  DateTime @default(now()) @map("created_at")

  user       User     @relation(fields: [userId], references: [id], onDelete: Cascade)

  @@index([userId, status])
  @@map("orders")
}
```

## 2. Thiết Lập Chính Sách Row Level Security (RLS) Trên Supabase
```sql
-- 1. Bật RLS cho bảng orders
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

-- 2. Tạo chính sách: Người dùng chỉ được xem đơn hàng của chính mình
CREATE POLICY "Users can only view their own orders"
ON orders FOR SELECT
USING (auth.uid() = user_id);
```

## 3. Kiến Trúc Hàng Đợi Redis BullMQ Xử Lý Tác Vụ Nặng
- **Producer:** API nhận yêu cầu xử lý (ví dụ: xuất báo cáo PDF 180 trang) $\to$ đẩy task vào Redis queue chỉ mất 2ms $\to$ trả mã `202 Accepted` ngay cho client.
- **Consumer/Worker:** Tiến trình nền độc lập lấy task từ Redis ra xử lý tuần tự, tự động thử lại 3 lần nếu gặp lỗi mạng (`attempts: 3, backoff: { type: 'exponential', delay: 1000 }`).
