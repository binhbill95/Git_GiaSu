# 3. User stories

## US-01 Đăng nhập

**Là** người dùng đã có tài khoản,
**tôi muốn** đăng nhập bằng username/password,
**để** truy cập chức năng phù hợp vai trò.

**Chấp nhận:** thông tin hợp lệ cấp access và refresh token; sai hoặc tài khoản khóa bị từ chối.

## US-02 Quản lý sản phẩm

**Là** ADMIN,
**tôi muốn** tạo/sửa/xóa, tìm kiếm và import sản phẩm,
**để** duy trì danh mục hàng hóa.

**Chấp nhận:** SKU/slug duy nhất; barcode có thể trống hoặc duy nhất; giá hợp lệ; ảnh hợp lệ.

## US-03 Điều chỉnh tồn kho

**Là** ADMIN hoặc WAREHOUSE,
**tôi muốn** điều chỉnh tồn kho,
**để** xử lý nhập, xuất, lỗi kiểm kê.

**Chấp nhận:** tồn mới và delta được ghi; số lượng không tạo log rỗng; có người thực hiện và ghi chú.

## US-04 Bán hàng POS

**Là** ADMIN hoặc SALES,
**tôi muốn** tạo đơn từ giỏ hàng,
**để** ghi nhận doanh thu và trừ tồn.

**Chấp nhận:** kiểm tra tồn từng dòng; gom dòng trùng; tạo tổng tiền; transaction trừ kho và ghi log; mã đơn duy nhất.

## US-05 Hủy đơn

**Là** người được quyền đổi trạng thái,
**tôi muốn** hủy đơn,
**để** hoàn kho đúng một lần.

**Chấp nhận:** hủy lặp không hoàn kho thêm; chỉ trạng thái hợp lệ mới được chuyển; ghi log CANCEL.

## US-06 Đơn nhập hàng

**Là** ADMIN hoặc WAREHOUSE,
**tôi muốn** tạo, duyệt và nhận đơn nhập,
**để** cập nhật tồn và giá vốn.

**Chấp nhận:** luồng `PENDING → APPROVED → RECEIVED`; nhận lặp không cộng tồn; nhận kho cập nhật cost price theo giá nhập, tổng tiền và thời gian nhận.

## US-07 Vận đơn

**Là** ADMIN hoặc WAREHOUSE,
**tôi muốn** tạo và cập nhật vận đơn,
**để** theo dõi giao hàng.

**Chấp nhận:** một vận đơn hoạt động trên đơn đang giao; luồng trạng thái hợp lệ; vận đơn delivered tự đồng bộ đơn sang completed.

## US-08 Báo cáo

**Là** ADMIN hoặc MANAGER,
**tôi muốn** xem và xuất báo cáo,
**để** theo dõi doanh thu, tồn kho và khách hàng.

**Chấp nhận:** tham số sai không trả 500; kết quả thống nhất với dữ liệu CSDL; có xem/in/xuất Excel nơi được hỗ trợ.

## US-09 AI kinh doanh

**Là** người dùng được phép,
**tôi muốn** hỏi doanh thu, sản phẩm bán chạy và tồn kho,
**để** nhận phân tích ngắn gọn.

**Chấp nhận:** chỉ nhận intent/period cho phép; số liệu lấy từ backend/CSDL; Gemini không tự truy cập CSDL; câu ngoài phạm vi bị từ chối.

