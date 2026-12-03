# 5. Đặc tả dữ liệu

Nguồn chuẩn: `backend/prisma/schema.prisma`.

## 14 model nghiệp vụ

1. Role
2. User
3. Category
4. Product
5. Customer
6. Order
7. OrderItem
8. StockLog
9. DeliveryPartner
10. Shipment
11. Supplier
12. PurchaseOrder
13. PurchaseOrderItem
14. AppSetting

## Enum

```text
RoleName: ADMIN, SALES, WAREHOUSE, MANAGER
OrderStatus: PENDING, CONFIRMED, SHIPPING, COMPLETED, CANCELLED
PaymentMethod: CASH, TRANSFER, CARD
StockLogType: IMPORT, EXPORT, ADJUST, CANCEL
ShipmentStatus: PENDING_PICKUP, IN_TRANSIT, DELIVERED, FAILED
PurchaseOrderStatus: PENDING, APPROVED, RECEIVED, CANCELLED
```

## Quan hệ chính

```text
Role 1 ─── * User
Category 1 ─── * Product
Customer 1 ─── * Order
User 1 ─── * Order
Order 1 ─── * OrderItem ─── * Product
Product 1 ─── * StockLog ─── * User
Supplier 1 ─── * PurchaseOrder ─── * PurchaseOrderItem ─── * Product
Order 1 ─── * Shipment ─── * DeliveryPartner
```

## Quy tắc dữ liệu

- Tiền lưu bằng `Decimal(12,2)`.
- SKU, order code, PO code, shipment code, slug và các trường unique phải không trùng.
- Barcode là nullable nhưng nếu có phải unique.
- Refresh token có thể null.
- `StockLog.quantity` là số nguyên dương; loại `EXPORT` mang ý nghĩa trừ.
- `before` và `after` phải ghi đúng tồn trước/sau.
- Migration mới không được sửa migration đã áp dụng.

## Seed/demo

Seed hiện có thể xóa dữ liệu nghiệp vụ trước tạo lại dữ liệu demo.

**Luôn làm rõ trước:**
- Đây là CSDL demo hay dữ liệu cần giữ.
- Có chạy migration trước seed không.
- Có sao lưu dữ liệu trước khi khôi phục demo không.

