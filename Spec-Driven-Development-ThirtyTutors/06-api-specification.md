# 6. Đặc tả API

Đây là bản đồ endpoint rút từ `routes_api.py`; implementation là contract cuối cùng. API hiện phục vụ local UI và không có access-token/RBAC middleware.

## Quy ước

- HTTP JSON dưới `/api/*`; trang UI do `routes_pages.py` phục vụ.
- Lỗi HTTP được trả bằng `HTTPException`/FastAPI response tương ứng.
- ID profile/conversation được kiểm tra ownership trong các endpoint liên quan; điều này không thay thế xác thực người dùng.
- Download dùng response attachment cho DOCX/ZIP; data-folder endpoints mở thư mục trên máy chủ local.

## Nhóm endpoint hiện có

| Nhóm | Endpoint chính | Mục đích |
|---|---|---|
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

- Khởi tạo bắt buộc: `init` (profile/conversation; legacy ephemeral config có trong code).
- Voice: `start_turn`, `audio_chunk`, `turn_complete`.
- Hands-free: `handsfree_start`, `handsfree_chunk`, `handsfree_stop`.
- Quiz: `quiz_answer`, `quiz_done`, `quiz_skip`.
- Đóng: `close`.

### Server → browser

Các event gồm `session_status`, `audio`, `transcript_in`, `transcript_out`, `turn_complete`, `mood_change`, `quiz_start`, `quiz_resume`, `waiting_long` và `error`. Payload chi tiết phải theo code/frontend hiện hành; tránh tạo contract thứ hai trong tài liệu mà chưa test.

## Yêu cầu khi đổi API

- Kiểm tra ownership profile/conversation ở server; trả 404 khi resource không thuộc profile theo cách đang dùng.
- Xác thực shape, trường bắt buộc, enum và dữ liệu audio/file trước khi xử lý.
- Không trả API key trong endpoint list/reference; tránh log payload nhạy cảm.
- `GET /api/app-info` chỉ công bố boolean `gemini_configured`; không bao giờ trả giá trị `GEMINI_API_KEY`.
- Thay đổi message WebSocket cần đồng bộ `static/UI/scripts/websocket.js`, audio/quiz clients và test routing.
