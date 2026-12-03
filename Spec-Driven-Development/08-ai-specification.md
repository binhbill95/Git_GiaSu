# 8. Đặc tả AI kinh doanh

## Phạm vi câu hỏi

AI chỉ được hỏi về:

- Doanh thu theo kỳ.
- So sánh doanh thu giữa hai kỳ.
- Sản phẩm bán chạy.
- Hàng tồn kho, tồn thấp và hết hàng.

Câu hỏi ngoài các chủ đề này phải được từ chối.

## Luồng xử lý

```text
Người dùng
  → frontend
  → POST /api/v1/ai/query
  → validate JWT/RBAC
  → validate question/intent/period
  → backend truy vấn Prisma facts
  → Gemini diễn đạt facts
  → backend trả kết quả kèm nguồn
```

## Ràng buộc an toàn

- Không cho model tạo SQL.
- Không cho model gọi repository/service tùy ý.
- Không cho model truy cập secret hoặc thay đổi CSDL.
- Chỉ danh sách intent và period được phép mới tiếp tục.
- Doanh thu từ CSDL là nguồn sự thật.
- Fallback có nhãn rõ ràng và dựa trên facts tính được.
- Không trình bày estimate tồn kho như dự báo chính xác.

## Tiêu chí chấp nhận

- Trả về doanh thu hiện kỳ/đối chiếu kỳ trước bằng số liệu CSDL.
- Trả top bán chạy theo dữ liệu đơn hoàn thành.
- Liệt kê tồn thấp/hết hàng theo quy tắc đã định nghĩa.
- Trả lỗi validation nếu yêu cầu thiếu/thay đổi ngoài allowlist.
- Khi Gemini unavailable, fallback vẫn phải đúng dữ liệu có sẵn.

