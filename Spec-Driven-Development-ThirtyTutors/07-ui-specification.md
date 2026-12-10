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
| `/admin/accounts` | Quản trị tài khoản: thống kê, tạo learner/editor, reset mật khẩu, import/export CSV |
| `/blog` | Blog công khai, chỉ hiển thị bài đã xuất bản |
| `/blog/{slug}` | Trang chi tiết bài viết công khai |
| `/blog/manage` | Admin/editor viết, lưu nháp, xuất bản và xóa bài viết |
| `/support` | Thông tin hỗ trợ công khai |
| `/handsfree-setup` | Enrollment và mic calibration |
| `/quiz-mode` | Test Yourself |
| `/whats-new` | Release notes |
| `/game-test-scene`, `/game-test-room-inspect` | Trang kiểm thử/phát triển nội bộ nếu asset tương ứng có trong source |

Khách có thể xem `/landing`, `/blog`, `/blog/{slug}`, `/support` và `/whats-new` mà không cần tài khoản. Nút bắt đầu học yêu cầu đăng nhập và quay lại destination học an toàn đã yêu cầu.

Phần lớn experience học tập còn được tổ chức thành modal/drawer trong learning page: settings, profile switcher, avatar, notes, quiz, stats và update notifications.

## Trang `/admin/accounts`

- Chỉ admin truy cập; layout gồm topbar điều hướng (Tài khoản, Bài viết, Hồ sơ), hero, 5 thẻ thống kê (học viên, biên tập viên, quản trị viên, hồ sơ, đang hoạt động), panel tạo tài khoản, panel import CSV và bảng tài khoản.
- Bảng hiển thị avatar/chữ viết tắt, tên, username, hồ sơ, ngày tạo, trạng thái và thao tác. Tìm kiếm theo tên/username/hồ sơ và lọc theo vai trò (learner/editor/admin) chạy phía client; badge phân biệt từng vai trò.
- Tạo tài khoản dùng form có chọn vai trò `learner`/`editor`; cả hai đều được tạo kèm profile học tập. Thành công hiển thị thông báo và tải lại danh sách.
- Đặt lại mật khẩu mở dialog cho learner và editor (không có admin), yêu cầu mật khẩu mới tối thiểu 8 ký tự; không hiển thị hoặc tải mật khẩu hiện tại.
- Import CSV dùng file picker, hiển thị tên/kích thước tệp, nút tải CSV mẫu và bảng kết quả từng dòng (thành công/lỗi). Export CSV tải trực tiếp qua endpoint admin.
- Trang dùng `admin.css` riêng, responsive cho desktop/tablet/mobile và có trạng thái `aria-live` cho thông báo.

## Trang `/blog` và `/blog/{slug}`

- Trang công khai, dùng layout marketing hiện có; `/blog` hiển thị hero giới thiệu và lưới card bài viết đã xuất bản (tiêu đề, mô tả ngắn, ngày, tác giả).
- `/blog/{slug}` hiển thị tiêu đề, ngày, tác giả, mô tả ngắn và nội dung Markdown đã render an toàn; có link quay lại danh sách.
- Bài nháp không xuất hiện và trả 404 khi truy cập trực tiếp; trạng thái rỗng có thông báo riêng.
- `blog.css` chịu trách nhiệm cho cả hai trang, responsive và hỗ trợ theme sáng/tối của `base.css`.

## Trang `/blog/manage`

- Chỉ admin/editor truy cập; learner/khách bị chuyển hướng về `/blog`. Editor thấy link "Quản lý bài viết" trong menu tài khoản; chỉ admin thấy thêm link "Quản lý tài khoản".
- Layout hai cột: danh sách bài viết (tìm kiếm, lọc trạng thái, chọn bài) và form biên tập (tiêu đề, slug, mô tả, nội dung Markdown, trạng thái, nút lưu/xóa/xem bài).
- Tạo bài mới, lưu nháp hoặc xuất bản; slug để trống sẽ được server tạo và hiển thị lại sau khi lưu. Nút "Xem bài" chỉ hiện với bài đã xuất bản.
- Xóa bài yêu cầu xác nhận; thông báo lỗi/thành công dùng `aria-live`. Trang dùng `admin.css` + `blog_admin.css`, responsive cho desktop/tablet/mobile.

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
