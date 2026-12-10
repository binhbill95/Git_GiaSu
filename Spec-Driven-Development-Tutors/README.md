# Spec-Driven Development — TutorFlow

Đây là bộ đặc tả **as-built** cho TutorFlow (formerly ThirtyTutors): ứng dụng tự host giúp người học luyện nói ngoại ngữ theo thời gian thực với Gemini Live API. Nội dung được đối chiếu từ mã nguồn hiện tại; tài liệu kiến trúc mục tiêu trong `13-target-architecture.md` được tách riêng và chưa phải behavior đã triển khai. Bộ này không thay thế `README.md` của dự án.

## Phạm vi

- Dự án: TutorFlow, Python/FastAPI với giao diện HTML/CSS/JavaScript.
- Dữ liệu hồ sơ, hội thoại, quiz và voice enrollment được lưu cục bộ.
- Gemini Live API xử lý hội thoại giọng nói; Gemini text model hỗ trợ tóm tắt định kỳ.
- Chỉ dùng để mô tả ứng dụng hiện hữu. Các yêu cầu sản phẩm tương lai cần được ghi riêng và xác nhận trước khi triển khai.
- Định hướng triển khai tương lai là web app multi-user nội bộ qua domain/CA nội bộ; xem `13-target-architecture.md`. Không được hiểu các yêu cầu mục tiêu đó là hiện đã có.
- Bộ `Spec-Driven-Development/` cạnh thư mục này mô tả một ứng dụng bán balo–túi xách khác; không áp dụng các nghiệp vụ hoặc kiến trúc của bộ đó cho TutorFlow.

## Nguồn sự thật

1. Mã nguồn hiện hành quyết định hành vi đang chạy; đặc biệt `thirtytutors/main.py`, `routes_pages.py`, `routes_api.py`, `live_session.py`, `memory.py`, `quizzes.py`, `profiles_store.py` và `constants.py`.
2. `README.md`, `pyproject.toml` và `.github/workflows/ci-cd.yml` mô tả cách cài đặt, dependency và kiểm tra.
3. Tài liệu này ghi nhận trạng thái hiện hữu, không chứng minh tính đúng đắn của mọi hành vi hay tạo ra cam kết bảo mật/vận hành mới.

## Quy ước trạng thái

- **Hiện có**: được thể hiện trong implementation hoặc test.
- **Chưa xác minh**: cần chạy hoặc kiểm tra thủ công trước khi xem là tiêu chí đã đạt.
- **Đề xuất**: hướng dẫn cho thay đổi tương lai, không phải tính năng hiện tại.

## Quy trình đổi tính năng

1. Ghi mục tiêu người dùng và tiêu chí chấp nhận trong story/functional spec.
2. Đọc implementation liên quan trước khi chốt yêu cầu; đánh dấu rõ hành vi hiện tại và thay đổi mong muốn.
3. Cập nhật các phần API, dữ liệu, UI, AI và kiểm thử có liên quan; không chép nguyên kiến trúc của dự án khác.
4. Thêm hoặc cập nhật test phù hợp trước/sát với thay đổi.
5. Triển khai nhỏ, giữ dữ liệu người dùng hiện hữu và khả năng phục hồi.
6. Chạy test/lint phù hợp, ghi lệnh và kết quả thật; kiểm thử thủ công cho luồng audio/avatar khi cần.
7. Cập nhật đặc tả để phản ánh hành vi mới sau khi đã xác minh.

## Tài liệu

| Tệp | Nội dung |
|---|---|
| `01-constitution.md` | Công nghệ, ranh giới và nguyên tắc bất biến |
| `02-product-vision.md` | Mục đích sản phẩm và người dùng |
| `03-user-stories.md` | Nhu cầu và tiêu chí chấp nhận |
| `04-functional-specification.md` | Luồng nghiệp vụ hiện có |
| `05-data-specification.md` | Lưu trữ, dữ liệu và vòng đời |
| `06-api-specification.md` | HTTP API và WebSocket |
| `07-ui-specification.md` | Trang và hành vi giao diện |
| `08-ai-specification.md` | Gemini, prompt, tool và audio |
| `09-nonfunctional-specification.md` | Cài đặt, quyền riêng tư, khả năng phục hồi |
| `10-implementation-plan.md` | Quy trình triển khai thay đổi |
| `11-task-breakdown.md` | Bản đồ phạm vi và các việc xác minh tài liệu |
| `12-test-specification.md` | Test hiện có và kiểm thử chấp nhận |
| `13-target-architecture.md` | Yêu cầu kiến trúc cho triển khai multi-user nội bộ trong tương lai |
| `14-deploy.md` | Kiến trúc đã deploy và quy trình triển khai trên VM Ubuntu: HTTPS, CA, WSS, firewall, auth |
