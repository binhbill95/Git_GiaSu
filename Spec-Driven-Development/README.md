# Spec-Driven Development - Balo–Túi xách

Thư mục này chuyển đồ án thành bộ đặc tả có thể kiểm chứng trước khi lập trình. Mỗi yêu cầu nghiệp vụ được mô tả bằng mục tiêu, ràng buộc, luồng chính, ngoại lệ, dữ liệu và tiêu chí chấp nhận.

## Nguyên tắc

1. Mã nguồn hiện hành và Prisma schema là nguồn sự thật.
2. Backend thực thi xác thực, phân quyền và quy tắc tồn kho.
3. Gemini không được sinh truy vấn SQL hoặc thực hiện thay đổi dữ liệu.
4. Mọi thay đổi ảnh hưởng đến dữ liệu phải có migration và test.
5. Không ghi bí mật, khóa API hoặc thông tin khách hàng thật vào đặc tả.

## Cấu trúc

```text
Spec-Driven-Development/
├── README.md
├── 01-constitution.md
├── 02-product-vision.md
├── 03-user-stories.md
├── 04-functional-specification.md
├── 05-data-specification.md
├── 06-api-specification.md
├── 07-ui-specification.md
├── 08-ai-specification.md
├── 09-nonfunctional-specification.md
├── 10-implementation-plan.md
├── 11-task-breakdown.md
└── 12-test-specification.md
```

## Quy trình khi đổi tính năng

1. Cập nhật product vision hoặc user story.
2. Viết luồng, validation, quyền và dữ liệu liên quan.
3. Cập nhật API, UI và migration nếu cần.
4. Viết test chấp nhận trước khi thay đổi implementation.
5. Kiểm tra build/test liên quan.
6. Cập nhật tài liệu đã bị lệch; không sửa migration đã áp dụng.

