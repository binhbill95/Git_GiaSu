# 7. Đặc tả giao diện

## Công nghệ và phân phối

- Giao diện là HTML, CSS và JavaScript phía client; page shells được render/serve bởi FastAPI.
- Static UI, scripts, styles và vendor libraries được đóng gói trong `thirtytutors/static`.
- Runtime avatar/voice/photo và marketing assets được serve từ thư mục dữ liệu người dùng.
- Có thể mở trong desktop WebView hoặc trình duyệt local; micro permission/audio behavior cần kiểm thử trên browser thực.

## Trang hiện có

| Route | Mục đích |
|---|---|
| `/` | Public landing page |
| `/learn` | Authenticated learning/conversation experience |
| `/landing` | Landing page |
| `/login` | Đăng nhập trước khi vào luồng học |
| `/get-started` | Onboarding |
| `/avatar-select` | Chọn tutor/avatar, voice, ngôn ngữ và tạo conversation |
| `/profiles` | Chọn/quản lý profile |
| `/support` | Thông tin hỗ trợ công khai |
| `/handsfree-setup` | Enrollment và mic calibration |
| `/quiz-mode` | Test Yourself |
| `/whats-new` | Release notes |
| `/game-test-scene`, `/game-test-room-inspect` | Trang kiểm thử/phát triển nội bộ nếu asset tương ứng có trong source |

Khách có thể xem `/landing`, `/support` và `/whats-new` mà không cần tài khoản. Nút bắt đầu học yêu cầu đăng nhập và quay lại destination học an toàn đã yêu cầu.

Phần lớn experience học tập còn được tổ chức thành modal/drawer trong learning page: settings, profile switcher, avatar, notes, quiz, stats và update notifications.

## Hành vi UX

- Profile có thể được giữ đăng nhập/active cục bộ giữa lần mở app; đây không phải xác thực tài khoản.
- Người dùng phải chọn hoặc tạo language conversation trước khi có phiên học được lưu.
- Conversation giữ cấu hình riêng; đổi cài đặt profile mặc định không đồng nghĩa sửa lại mọi conversation.
- Hiển thị trạng thái kết nối, lỗi Gemini, trạng thái model hands-free và trạng thái chờ phản hồi.
- Khi quiz mở, chặn voice input để tránh trộn câu trả lời quiz với hội thoại.
- Settings cung cấp dữ liệu/stats, mic, backup, update và thông tin app theo module hiện tại.
- Tên conversation/ngôn ngữ có thể Unicode; file download cần filename encoding tương thích browser.

## Kiểm thử UI

- Xác nhận trang và static modules tải đúng MIME type.
- Kiểm tra onboarding/profile/conversation flow, permission microphone, push-to-talk, hands-free, quiz, reconnect và backup.
- Kiểm tra viewport responsive và WebView/browser riêng; các kiểm thử audio/3D thực tế không được coi là đã đạt chỉ từ unit test.
