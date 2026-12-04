# 2. Tầm nhìn sản phẩm

## Sản phẩm

TutorFlow (formerly ThirtyTutors) là ứng dụng tự host để luyện hội thoại nói ngoại ngữ theo thời gian thực. Người học chọn ngôn ngữ, giọng/persona, kịch bản và độ khó; nói qua microphone; nghe tutor trả lời bằng audio trong khi avatar 3D diễn hoạt. Ứng dụng lưu tiến trình và ngữ cảnh học trên máy để tiếp tục ở phiên sau.

## Người dùng và nhu cầu

| Người dùng | Nhu cầu |
|---|---|
| Khách | Xem nội dung giới thiệu, trợ giúp và ghi chú phiên bản trước khi đăng nhập |
| Học viên | Đăng nhập vào tài khoản do quản trị viên cấp, thực hành nói/nghe và giữ tiến độ qua nhiều buổi |
| Quản trị viên | Tạo tài khoản học viên và quản lý các profile cục bộ; không nhập Gemini key |

Account là danh tính đăng nhập; profile tiếp tục phân tách dữ liệu học và được gán quyền sở hữu cho account. Đây là xác thực cục bộ, không phải tài khoản cloud hay dịch vụ multi-tenant hosted.

## Giá trị cốt lõi hiện có

- Hội thoại giọng nói hai chiều qua Gemini Live API.
- Persona, scenario, ngôn ngữ native/target, voice và difficulty theo conversation.
- Sửa lỗi, dạy từ vựng và quiz tương tác trong phiên.
- Lưu turns, summary, từ cần ôn, lesson notes và kết quả quiz.
- Có thể enroll voice theo từng microphone để lọc audio trong hands-free mode.
- Profile stats/milestones, xuất notes DOCX, backup/restore profile.
- UI web chạy local hoặc được mở trong desktop WebView.

## Phạm vi chưa được khẳng định

Các mục dưới đây không được xem là tính năng/đảm bảo hiện hành nếu không có implementation và test chứng minh: dùng như dịch vụ hosted nhiều người, tài khoản cloud/sync, quản trị tổ chức, thanh toán, bảo đảm độ chính xác giáo dục, hoặc lưu trữ voice/transcript ngoài nhà cung cấp AI được gọi trực tiếp.

## Thành công theo góc nhìn người học

- Người học có thể tạo profile và ít nhất một conversation mà không cần cấu hình backend riêng.
- Khi server có Gemini key hợp lệ, người học có thể bắt đầu phiên, gửi audio và nhận phản hồi.
- Sau reconnect/restart, lịch sử và dữ liệu học cục bộ vẫn tồn tại; phiên mới có thể được gieo summary/vocabulary liên quan.
- Các tính năng tùy chọn không cấu hình (Langfuse, auto-backup) không ngăn luồng học thông thường.
