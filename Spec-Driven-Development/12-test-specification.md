# 12. Đặc tả kiểm thử

## Nhóm test

| Nhóm | Vị trí | Mục tiêu |
|---|---|---|
| Unit upload | `backend/tests/unit/upload.service.test.js` | Validation file, cleanup |
| Unit auth | `backend/tests/unit/auth.service.test.js` | Login, refresh, password |
| Unit order | `backend/tests/unit/order.service.test.js` | Bán hàng và lọc đơn |
| Unit product | `backend/tests/unit/product.service.test.js` | CRUD và lọc sản phẩm |
| Unit purchase order | `backend/tests/unit/purchaseOrder.service.test.js` | Luồng nhập hàng |
| Smoke/API | `backend/tests/smoke.test.js` | RBAC, tồn kho, đơn, nhập hàng, bảo mật |
| AI | `backend/tests/ai.test.js` | Phạm vi, facts, fallback |
| Integration | `backend/tests/integration/api.integration.test.js` | REST API CRUD và trạng thái |

## Case bắt buộc

### Authentication

- Đăng nhập đúng: `200`, nhận access/refresh token.
- Sai mật khẩu: `401`.
- Refresh token rotate: token cũ không tái sử dụng.
- Logout thay refresh token thành null.

### RBAC

- Route ADMIN bị từ chối với role khác.
- Route SALES được phép tạo đơn.
- WAREHOUSE được phép điều chỉnh tồn.
- MANAGER truy cập report/analytics theo route.

### Product/upload

- Đuôi/MIME không khớp chữ ký ảnh bị từ chối.
- Thiếu file upload bị từ chối.
- File không an toàn không được cleanup.
- Xóa ảnh mồ côi; giữ ảnh đang tham chiếu sản phẩm.

### Order

- Dòng trùng sản phẩm được gộp.
- Không bán vượt tồn.
- Hủy hai lần chỉ hoàn kho một lần.
- Thay đổi status sai bị từ chối.

### Purchase order

- Tạo → duyệt → nhận.
- Nhận lặp không cộng kho thêm.
- Không hủy phiếu đã nhận.

### AI

- Query cần authentication.
- Intent/period ngoài allowlist bị validate.
- Revenue lấy số liệu hiện tại, so sánh kỳ trước đúng kỳ.
- Câu ngoài phạm vi được từ chối.

## Kết quả đã xác minh

Lần kiểm tra upload đã xác minh `5/5` test đạt.

## Kết quả chưa xác minh

- Smoke/API với PostgreSQL cần CSDL đang chạy tại `localhost:5433`.
- Integration API cần seed/demo hoặc fixture độc lập.
- Một số unit test cần sửa cơ chế dynamic import/module mocking tương thích runtime.
- Script test cần bao gồm toàn bộ thư mục unit/integration nếu muốn npm test là lệnh tổng.
- Kiểm thử UI cần chạy thủ công và ghi log/bằng chứng.

## Quy trình báo cáo

Mỗi lần chạy ghi:

- Ngày giờ.
- Phiên bản commit hoặc thay đổi đang test.
- Lệnh chạy.
- Tổng test/pass/fail/skip.
- Lỗi hoặc lý do bị chặn.
- Người thực hiện.
