# 6. Đặc tả API

Đây là bản đồ endpoint rút từ `routes_api.py` và `routes_auth.py`; implementation là contract cuối cùng. API và các trang học tập yêu cầu phiên đăng nhập; ngoại lệ công khai là `/api/auth/status`, `/api/auth/login` và chỉ `GET /api/support` để khách xem thông tin hỗ trợ.

## Quy ước

- HTTP JSON dưới `/api/*`; trang UI do `routes_pages.py` phục vụ.
- Lỗi HTTP được trả bằng `HTTPException`/FastAPI response tương ứng.
- Middleware kiểm tra session cookie và role cho API/trang được bảo vệ. Trang `/`, `/landing`, `/support`, `/whats-new` và `GET /api/support` công khai; `/learn`, onboarding, profile, account management, API dữ liệu học tập và WebSocket vẫn yêu cầu đăng nhập. Route học bị chặn chuyển tới `/login?next=...`; `next` chỉ nhận route nội bộ trong allowlist. Learner chỉ truy cập profile đã gán cho account; admin xem mọi profile. Các endpoint theo conversation tiếp tục kiểm tra conversation thuộc profile trên URL.
- Request thay đổi dữ liệu từ trình duyệt phải cùng origin. WebSocket yêu cầu session hợp lệ, Origin cùng host và profile thuộc account (trừ admin).
- Download dùng response attachment cho DOCX/ZIP; data-folder endpoints mở thư mục trên máy chủ local.

## Nhóm endpoint hiện có

| Nhóm | Endpoint chính | Mục đích |
|---|---|---|
| Auth | `GET /api/auth/status`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`, `POST /api/auth/change-password` | Bootstrap status, đăng nhập, thông tin account và quản lý session/password |
| Account admin | `GET/POST /api/admin/accounts`, `PUT /api/admin/accounts/{account_id}/password` | Liệt kê/tạo learner và reset mật khẩu; server không nhận role từ client |
| Reference data | `GET /api/voices`, `/languages`, `/models`, `/scenarios`, `/avatars` | Lựa chọn cấu hình UI |
| App info/update | `/api/app-info`, `/api/update-status`, `/api/update-app`, `/api/update-assets`, `/api/update-marketing-assets`, `/api/download-progress`, `/api/restart-app`, `/api/whats-new-status`, `/api/release-notes/{version}` | Thông tin phiên bản, update và thông báo |
| Local folders | `POST /api/open-data-folder`, `/api/open-backups-folder` | Mở thư mục local |
| Profiles | `GET/POST /api/profiles`, `GET/PUT/DELETE /api/profiles/{profile_id}` | Quản lý profile |
| Backup/stats | `GET /api/profiles/{profile_id}/export`, `POST /api/profiles/import`, `POST .../check-auto-backup`, `GET .../stats`, `GET .../milestone-status` | Backup, khôi phục, thống kê |
| Microphone/enrollment | `GET .../mic-status`, `/api/voice-enrollment-sentences`, `/api/speech-detection-status`, `GET/POST/DELETE .../voice-enrollment`, `/api/threshold-test-sentences`, `POST .../voice-enrollment-test` | Thiết lập hands-free |
| Conversations | `GET/POST .../conversations`, `GET/PUT/DELETE .../conversations/{conversation_id}`, `PUT .../active-conversation` | Quản lý conversation |
| Notes/export | `GET .../notes`, `GET .../notes/export.docx` | Vocabulary, lesson notes và DOCX |
| Quiz review | `GET .../reviewable-quiz`, `POST .../reviewable-quiz/start`, `POST .../{quiz_id}/answer`, `POST .../{quiz_id}/finish` | Test Yourself |

Các route đầy đủ và method nên được kiểm tra trực tiếp trong `routes_api.py` khi thêm/chỉnh API.

## WebSocket `/ws/session`

### Browser → server

- Handshake yêu cầu session cookie còn hiệu lực và Origin cùng host.
- Khởi tạo bắt buộc: `init` với profile đã gán cho account (admin có thể chọn mọi profile); không còn phiên hội thoại anonymous/ephemeral.
- Voice: `start_turn`, `audio_chunk`, `turn_complete`.
- Hands-free: `handsfree_start`, `handsfree_chunk`, `handsfree_stop`.
- Quiz: `quiz_answer`, `quiz_done`, `quiz_skip`.
- Đóng: `close`.

### Server → browser

Các event gồm `session_status`, `audio`, `transcript_in`, `transcript_out`, `turn_complete`, `mood_change`, `quiz_start`, `quiz_resume`, `waiting_long` và `error`. Payload chi tiết phải theo code/frontend hiện hành; tránh tạo contract thứ hai trong tài liệu mà chưa test.

## Yêu cầu khi đổi API

- Bảo vệ API/trang bằng middleware; kiểm tra role và ownership profile/conversation ở server; trả 404 cho profile không thuộc learner để không tiết lộ ID.
- Không thêm public account registration hoặc tham số role cho learner; tạo admin đầu tiên qua `python -m thirtytutors.auth_cli create-admin`.
- Xác thực shape, trường bắt buộc, enum và dữ liệu audio/file trước khi xử lý.
- Không trả API key trong endpoint list/reference; tránh log payload nhạy cảm.
- `GET /api/app-info` chỉ công bố boolean `gemini_configured`; không bao giờ trả giá trị `GEMINI_API_KEY`.
- Thay đổi message WebSocket cần đồng bộ `static/UI/scripts/websocket.js`, audio/quiz clients và test routing.
