# 9. Đặc tả phi chức năng

## Bảo mật

- BCrypt cho mật khẩu.
- Access/refresh secret qua environment.
- Refresh token được revoke/rotate.
- RBAC tại backend.
- Security headers và CORS.
- Rate limit.
- Không ghi token/password/API key vào log.
- Upload kiểm tra kiểu file và chữ ký nội dung.

## Hiệu năng

- Danh sách hỗ trợ pagination.
- Truy vấn report không quét nông dịch vụ ngoài index hợp lệ.
- Không dùng realtime polling không cần thiết.
- Form nặng phải có loading state.

## Tin cậy

- Bán hàng, hủy đơn, nhận hàng dùng transaction hoặc compare-and-set phù hợp.
- Không cộng tồn hai lần khi nhận lặp.
- Không hoàn kho hai lần khi hủy lặp.
- Không giao tiếp thành công khi API thất bại.

## Khả năng duy trì

- Route → controller → service → repository pattern.
- Zod validation tập trung.
- Migration Prisma đồng bộ schema.
- Test nằm gần module và có thể chạy bằng script.

## Vận hành

- Backend cổng 3000.
- Frontend cổng 5174 trong cấu hình hiện tại.
- PostgreSQL cổng host 5433.
- Docker volume giữ dữ liệu PostgreSQL.
- Swagger tại `/api/docs` theo mã backend hiện hành.

## Lưu ý

- README có thể chứa cổng hoặc URL cũ; khi mâu thuẫn với Vite config, env và server config thì mã runtime là nguồn chuẩn.

