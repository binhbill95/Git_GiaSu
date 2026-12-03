# 4. Đặc tả chức năng

## 4.1 Xác thực và phân quyền

- Các route nghiệp vụ yêu cầu access token hợp lệ.
- Các role: `ADMIN`, `SALES`, `WAREHOUSE`, `MANAGER`.
- Refresh token được lưu ở database và rotate khi refresh.
- Logout thu hồi refresh token.
- Frontend chỉ ẩn menu; backend mới là nơi thực thi RBAC.

## 4.2 Danh mục

- CRUD danh mục.
- Mã `slug` duy nhất.
- Chỉ thao tác `ADMIN`.
- Sản phẩm phải thuộc một danh mục.

## 4.3 Sản phẩm

- Trường bắt buộc: tên, SKU, giá, danh mục.
- SKU và slug phải duy nhất.
- Barcode tùy chọn và duy nhất.
- Giá trị kho mặc định là 0.
- Có tìm kiếm theo tên/SKU/barcode và lọc danh mục/trạng thái/tồn.
- Xóa sản phẩm phải tuân thủ ràng buộc đơn hàng/phiếu nhập đang tham chiếu.

## 4.4 Khách hàng

- Tạo/sửa/xem/xóa theo quy tắc route hiện hành.
- Số điện thoại duy nhất.
- Đơn hàng tham chiếu khách hàng.

## 4.5 Đơn hàng

- Tạo bởi `ADMIN`, `SALES`.
- Dòng trùng sản phẩm phải được gộp.
- Kiểm tra đủ tồn trước trừ.
- Trạng thái:
  - `PENDING`
  - `CONFIRMED`
  - `SHIPPING`
  - `COMPLETED`
  - `CANCELLED`
- Chuyển trạng thái không hợp lệ phải bị chặn.
- Hủy đơn hoàn kho và ghi log một lần.

## 4.6 Tồn kho

- Điều chỉnh bởi `ADMIN`, `WAREHOUSE`.
- Log gồm sản phẩm, người thực hiện, loại, trước/sau và số lượng.
- Điều chỉnh bằng 0 không tạo log.
- Không được tồn âm trái quy tắc.

## 4.7 Đơn nhập hàng

- Tạo/duyệt bởi `ADMIN`, `WAREHOUSE`.
- Nhận hàng cập nhật tồn và giá vốn.
- Nhận lặp phải idempotent.
- Không cho hủy đơn nhập đã nhận.

## 4.8 Vận đơn

- Xem bởi role đã đăng nhập.
- Tạo/sửa/đổi trạng thái bởi `ADMIN`, `WAREHOUSE`.
- Quản lý đối tác bởi `ADMIN`.
- Trạng thái:
  - `PENDING_PICKUP`
  - `IN_TRANSIT`
  - `DELIVERED`
  - `FAILED`
- `DELIVERED` đồng bộ đơn thành `COMPLETED`.

## 4.9 AI

- Endpoint query yêu cầu đăng nhập và role được phép.
- Câu hỏi chỉ được phép intent/period trong allowlist.
- Facts được backend tính trước.
- Khi LLM unavailable, fallback phải ghi rõ nguồn và không bịa số.

