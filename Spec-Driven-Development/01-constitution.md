# 1. Hiến chương kỹ thuật

## Công nghệ bắt buộc

- Frontend: React, Vite và Ant Design.
- Backend: Node.js ES modules, Express.
- Cơ sở dữ liệu: PostgreSQL 16.
- ORM: Prisma.
- Xác thực: JWT Access/Refresh Token và BCrypt.
- Upload: Multer với kiểm tra chữ ký nội dung ảnh.
- AI: Gemini chỉ được dùng để phân loại ý định và diễn đạt kết quả đã tính.

## Kiến trúc bắt buộc

```text
React SPA
  → /api/v1
  → Express routes
  → controllers
  → services
  → repositories
  → Prisma
  → PostgreSQL
```

## Quy tắc bất biến

- Không chấp nhận input nghiệp vụ chưa validate.
- Không tin role trong frontend để thay quyền backend.
- Không cho AI truy cập trực tiếp CSDL hoặc chạy SQL.
- Không cho phép tồn kho âm khi bán hoặc điều chỉnh sai quy tắc.
- Mỗi thay đổi tồn kho phải có `StockLog` và người thực hiện.
- Các nghiệp vụ nhận kho, hủy đơn, bán hàng và hoàn kho phải có transaction.
- Không xóa dữ liệu nghiệp vụ bằng seed trên môi trường dữ liệu cần giữ.
- Không hard-code secret trong mã nguồn.

## Định nghĩa hoàn thành

Một tính năng được xem là hoàn thành khi:

1. Có đặc tả và tiêu chí chấp nhận.
2. API, validation, RBAC, service và dữ liệu được triển khai đồng bộ.
3. UI xử lý loading, lỗi, thành công và dữ liệu rỗng.
4. Test unit/integration/smoke phù hợp đã chạy.
5. Tài liệu API, dữ liệu hoặc vận hành đã được cập nhật.

