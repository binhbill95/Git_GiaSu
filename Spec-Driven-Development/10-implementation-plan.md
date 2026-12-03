# 10. Kế hoạch implementation

## Khi thêm endpoint

1. Xác nhận user story và RBAC.
2. Viết Zod schema.
3. Thêm route và middleware.
4. Thêm controller.
5. Thêm service business logic.
6. Thêm repository query nếu cần.
7. Cập nhật Swagger/docs.
8. Viết unit/integration test.

## Khi đổi CSDL

1. Cập nhật `backend/prisma/schema.prisma`.
2. Tạo migration mới bằng Prisma.
3. Chạy migration trên CSDL demo.
4. Chạy `prisma generate`.
5. Cập nhật seed nếu dữ liệu demo cần thay đổi.
6. Cập nhật ERD/tài liệu API liên quan.
7. Không sửa migration cũ đã áp dụng.

## Khi sửa frontend

1. Xác nhận route guard và menu role.
2. Tái sử dụng service API.
3. Xử lý loading/error/empty.
4. Xác nhận form và type dữ liệu gửi lên.
5. Chạy build và lint liên quan.

## Khi sửa AI

1. Cập nhật allowlist/validation.
2. Cập nhật truy vấn facts có định nghĩa.
3. Cập nhật fallback.
4. Cập nhật `docs/ai-integration.md`.
5. Cập nhật AI test.

