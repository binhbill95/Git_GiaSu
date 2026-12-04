# 9. Đặc tả phi chức năng

## Quyền riêng tư

- Local-first: profile, SQLite, voice embedding, assets và backup trên per-user data directory.
- Nội dung phiên được gửi trực tiếp tới Gemini khi dùng tính năng AI; “local” không có nghĩa audio/transcript không rời máy.
- Langfuse tùy chọn; khi bật, cần đặc tả chính xác dữ liệu span trước khi thêm field mới.
- Gemini key chỉ cấu hình ở server qua môi trường; không đưa key vào response, browser payload, log hoặc backup. Profile có thể còn dữ liệu key cũ trên disk nhưng runtime bỏ qua, API không trả và backup/import loại bỏ.
- Langfuse tracing credentials vẫn thuộc cấu hình profile hiện tại; storage layer không mã hóa chúng. Bảo vệ tài khoản OS/data directory và backup là bắt buộc.
- Không ghi API key, transcript thật, raw audio hay profile data vào logs/test artifacts.
- Login dùng scrypt với salt ngẫu nhiên, session cookie HttpOnly/SameSite=Strict (12 giờ) và server chỉ lưu hash token; lỗi đăng nhập được giới hạn theo username/IP. Trang `/landing`, `/support`, `/whats-new` và `GET /api/support` công khai để duyệt nội dung; trang học, onboarding, profile, API dữ liệu học tập và WebSocket yêu cầu đăng nhập. Admin-only operations và profile ownership được kiểm tra server-side.
- WebSocket từ trình duyệt phải có Origin cùng host, session hợp lệ và profile thuộc account; không cho session anonymous/ephemeral.
- Bootstrap admin chỉ qua CLI trên máy chạy ứng dụng; account provisioning công khai không có và API tạo learner không nhận role từ client.

## Khả năng phục hồi dữ liệu

- JSON writes atomic và giữ backup bản hợp lệ gần nhất.
- SQLite dùng WAL; DB tables/migrations khởi tạo idempotent.
- Profile export/import là cơ chế khôi phục đầy đủ; test cần bao phủ replace, lặp lại và file thiếu/không hợp lệ.
- Xóa profile/conversation có tác động liên đới; cần test dữ liệu con và backup trước khi đổi.

## Tính sẵn sàng và lỗi

- App cần mạng để kết nối Gemini và tải asset/update; không hứa có tutoring offline.
- Startup không đợi speaker model warm-up hoàn tất; frontend có endpoint trạng thái.
- Langfuse là tùy chọn, lỗi không làm gián đoạn session.
- Gemini connection/reconnect/watchdog có trạng thái và lỗi riêng; timeout không được báo như tutor đã trả lời.

## Tương thích

- Python package khai báo Python 3.11+; CI hiện xác minh 3.11–3.13.
- Windows/macOS là mục tiêu README; Linux chưa được README xác nhận chính thức.
- Browser/WebView cần microphone, speaker, WebSocket, audio playback và khả năng render 3D; cần smoke test trên từng môi trường mục tiêu.

## Hiệu năng

- Transcript và quiz lưu theo record SQLite, không rewrite toàn bộ file JSON mỗi turn.
- CPU/torch work như enrollment/verification chạy ngoài event loop theo các call site hiện hành.
- Không đưa thao tác nặng hoặc download dài vào event loop/request blocking.

## Quan sát/vận hành

- Server bind mặc định `127.0.0.1:8000`; dùng `0.0.0.0` chỉ khi người dùng chủ động cần truy cập mạng.
- Langfuse không bắt buộc; keys phải do người dùng cung cấp.
- Runtime assets tải riêng, core và marketing version độc lập.
- Backup tự động chỉ được kiểm tra khi app được dùng; không phải OS-level scheduler.
