# 5. Đặc tả dữ liệu

## Nơi lưu trữ

TutorFlow tiếp tục dùng thư mục dữ liệu do hệ điều hành quản lý (`platformdirs.user_data_dir("ThirtyTutors", appauthor=False)`) để giữ nguyên hồ sơ và lịch sử học hiện có sau khi đổi tên. Dữ liệu học không lưu trong source tree hoặc `site-packages`.

| Dữ liệu | Lưu trữ |
|---|---|
| Hồ sơ/cấu hình (bao gồm tùy chọn tracing) | `profiles.json`, bản phục hồi `profiles.json.bak` |
| Gemini API key dùng chung | Biến môi trường server `GEMINI_API_KEY`, không lưu trong profile |
| Conversation, turns, summary, vocabulary, lesson log, profile state | `memory.db` (SQLite) |
| Quiz sessions và quiz items | Cùng `memory.db`, module `quizzes.py` |
| Accounts, profile ownership, login attempts và server-side sessions | Cùng `memory.db`, module `auth.py` |
| Voice enrollment reference | `voice_enrollment/<profile_id>/<hashed-mic>/` |
| Avatar/voice/photo/marketing | `assets/` |
| Automatic profile backups | `backups/auto/` |

## Entity hiện có

- **Profile**: ID, name, cài đặt mặc định, mic/calibration, tùy chọn backup và tracing. API key Gemini không thuộc profile.
- **Conversation**: profile ID, name, config JSON, resumption handle/config identity, timestamps.
- **Turn**: conversation ID, sequence, role, text, timestamp.
- **Summary**: conversation ID, summary text, based-on turn, update time.
- **Vocab mistake/review term**: term, note, first/last seen, occurrence count, correct streak.
- **Lesson log**: timestamp và summary.
- **Profile state**: seconds studied, last active date, streak, seen milestones, last auto-backup time.
- **Quiz session/item**: quiz type/status/payload/progress/result và nội dung/câu trả lời từng item.
- **Account**: username chuẩn hóa, display name, hash mật khẩu scrypt, role (`admin`/`learner`), trạng thái active và thời điểm tạo.
- **Account profile**: liên kết duy nhất một profile với một account; quản trị viên có thể truy cập tất cả profile, learner chỉ được dùng profile đã gán.
- **Auth session**: SHA-256 của bearer token ngẫu nhiên, account ID, thời hạn; token gốc chỉ nằm trong cookie HttpOnly phía trình duyệt và không lưu trong DB.
- **Login attempt**: bộ đếm thất bại theo username/client host trong cửa sổ thời gian để hạn chế thử mật khẩu liên tục.
- **Voice enrollment**: NPY reference embedding và marker backend version; raw enrollment audio không phải reference artifact được lưu bởi module enrollment.

## Quy tắc lưu trữ hiện hành

- SQLite bật WAL và `synchronous=NORMAL`; table/index được khởi tạo idempotent lúc app start.
- SQLite migration hiện hành tạo bảng nếu chưa có, thêm cột `correct_streak` cho database cũ và ghi phiên bản migration xác thực trong `auth_schema_migrations`; không sửa file database của người dùng bằng test.
- Migration xác thực chỉ thêm bảng vào `memory.db`, không viết lại profile/conversation/transcript/quiz cũ. Lệnh bootstrap admin đầu tiên liên kết các profile cũ vào account quản trị để dữ liệu tiếp tục truy cập được.
- Không có form đăng ký hoặc chọn role công khai. Chỉ bootstrap CLI tạo admin đầu tiên; API quản trị chỉ tạo learner và đồng thời tạo profile mới.
- Mật khẩu demo dài 8–128 ký tự và được hash bằng scrypt (N=32768, r=8, p=1) với salt ngẫu nhiên riêng. Session ngẫu nhiên hết hạn sau 12 giờ; logout và reset/đổi mật khẩu thu hồi session liên quan.
- `profiles.json` được ghi qua temp file + `os.replace`; backup hiện có chỉ thay thế khi file đang có parse được.
- Import cùng profile ID là replace, không merge từng trường; import conversation được thiết kế để không nhân đôi rows khi chạy lại.
- Xóa profile/conversation cần dọn các dữ liệu liên quan; mọi thay đổi schema/storage phải có test migration/backup thích hợp.
- Gemini client đọc key dùng chung từ `GEMINI_API_KEY` trên server; API profile không nhận/trả key và backup mới không xuất key.
- Profile/backup cũ có thể còn trường `api_key` tại chỗ, nhưng runtime bỏ qua; API không trả trường này, export loại bỏ và import legacy không khôi phục nó. Việc chuyển đổi không xóa âm thầm dữ liệu cũ trên disk.

## Data retention và export

- Transcript đầy đủ được giữ tới khi người dùng xóa conversation/profile; summary chỉ là phần nén để gieo lại context, không thay thế transcript.
- Profile backup là zip có manifest và lịch sử học; backup mới không chứa Gemini key.
- Không đưa nội dung profile/backup thật vào test fixture, log hay tài liệu.
- Chính sách xóa tự động/retention theo thời hạn chưa được xác định trong implementation hiện hành.
