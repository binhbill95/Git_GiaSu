# 7. Đặc tả giao diện

## Công nghệ

- React functional components.
- Ant Design.
- Axios service riêng.
- React Router.
- Route guard theo role ở frontend.

## Màn hình

| Màn hình | Vai trò chính |
|---|---|
| Login | Tất cả |
| Dashboard | ADMIN, MANAGER |
| Categories | ADMIN |
| Products | ADMIN quản lý; role khác xem |
| Customers | ADMIN, SALES |
| POS | ADMIN, SALES |
| Orders | ADMIN, SALES, WAREHOUSE, MANAGER theo quyền |
| Accounts | ADMIN |
| Suppliers | ADMIN, WAREHOUSE |
| Purchase Orders | ADMIN, WAREHOUSE, MANAGER |
| Shipments | Theo route |
| Reports | ADMIN, MANAGER |
| Settings | ADMIN |
| AI Assistant | Role được phép |

## Yêu cầu chung

- Hiển thị loading khi gọi API.
- Hiển thị dữ liệu rỗng bằng trạng thái dễ hiểu.
- Hiển thị validation trước khi submit nếu có thể.
- Hiển thị lỗi API bằng thông báo cụ thể.
- Không báo lưu thành công nếu request thất bại.
- Không chứa bí mật hoặc dữ liệu nhạy cảm trong log console.
- Responsive đủ để demo giảng viên.

## Upload ảnh

- Chỉ nhận JPEG/PNG/WebP phù hợp backend.
- Giới hạn kích thước tối đa 5 MB.
- Xóa preview phải lưu `imageUrl = null`.
- Nếu tạo/sửa sản phẩm thất bại sau upload, dọn ảnh mới chưa gắn.
- Dọn ảnh cũ khi đổi/xóa ảnh hợp lệ.
- Không xóa ảnh đang được sản phẩm tham chiếu.

