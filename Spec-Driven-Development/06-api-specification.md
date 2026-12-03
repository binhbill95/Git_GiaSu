# 6. Đặc tả API

## Convention

- Base prefix: `/api/v1`.
- Request/response dùng JSON.
- Authentication: `Authorization: Bearer <accessToken>`.
- Response thành công: `{ success, message, data, meta }` theo helper hiện có.
- Lỗi: `{ success: false, message, errors }` theo error handler hiện có.

## Nhóm endpoint

| Nhóm | Endpoint cơ sở | Quyền chính |
|---|---|---|
| Auth | `/auth` | Public login/refresh; protected logout/me |
| Categories | `/categories` | Xem mọi role; viết ADMIN |
| Products | `/products` | Xem mọi role; CRUD ADMIN; tồn kho ADMIN/WAREHOUSE |
| Customers | `/customers` | ADMIN/SALES theo route |
| Orders | `/orders` | Xem; tạo ADMIN/SALES; đổi trạng thái ADMIN/SALES/WAREHOUSE |
| Users | `/users` | ADMIN |
| Delivery partners | `/delivery-partners` | Xem mọi role; quản lý ADMIN |
| Shipments | `/shipments` | Xem mọi role; viết ADMIN/WAREHOUSE |
| Suppliers | `/suppliers` | Xem mọi role; viết ADMIN/WAREHOUSE |
| Purchase orders | `/purchase-orders` | Xem ADMIN/WAREHOUSE/MANAGER; viết ADMIN/WAREHOUSE |
| Reports | `/reports` | Theo route |
| Upload | `/uploads` | ADMIN đối với upload/xóa |
| AI | `/ai` | Theo từng endpoint và role |
| Settings | `/settings` | Công khai đọc một số key; ADMIN sửa |
| System | `/system` | Health public |

## Validation bắt buộc

- Path param là id hợp lệ.
- Body tuân theo Zod schema.
- Query page/limit có giới hạn.
- Enum chỉ nhận giá trị nằm trong schema.
- Số lượng, giá tiền không âm ngoài quy tắc.
- File upload chỉ nhận ảnh và giới hạn kích thước.

## Trạng thái HTTP mong đợi

- `200`: truy vấn/cập nhật thành công.
- `201`: tạo tài nguyên thành công.
- `400`: input nghiệp vụ không hợp lệ.
- `401`: chưa xác thực hoặc token không hợp lệ.
- `403`: không đủ quyền.
- `404`: tài nguyên không tồn tại.
- `409`: xung đột unique/race hợp lệ.
- `429`: vượt rate limit.
- `500`: lỗi server không được che bằng fallback giả.

