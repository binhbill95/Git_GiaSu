# 16 — Ghi chú phát triển thêm (tháng 12/2026)

Ghi chú các phần được phát triển/thêm vào TutorFlow từ bản backup máy chủ Ubuntu
(10–11/12/2026), để đối chiếu khi đẩy code lên GitHub. Các commit mốc:

- `565f83f` — Merge bản backup Ubuntu 2026-12-10 (blog, cập nhật auth/admin, spec deploy, `Tutor_Deloy.bat`).
- `46bbb14` — Vá bảo mật F1 (zip-slip khi import backup profile + giới hạn dung lượng upload).
- Commit này — Widget hỗ trợ học viên, nền giảng viên mới, nội dung blog, spec 15 + file ghi chú này.

## 1. Khôi phục bản backup Ubuntu trên Windows

- Tạo `.venv` bằng Python 3.13 (máy không có 3.11 như README) và cài `pip install -e .`
  đầy đủ (gồm torch/librosa/scipy) + `webrtcvad-wheels` và `resemblyzer --no-deps`.
- Khôi phục 3 file vendor bị thiếu trong bản sao backup bằng `git restore`
  (`three.module.js`, `three.core.js`, `model-en-mixed.bin`).
- Giữ nguyên dữ liệu Windows sẵn có (không ghi đè bằng dữ liệu trong bản backup);
  dữ liệu cũ được snapshot trước lần chạy đầu.
- Chạy server phải dùng UTF-8 (`python -X utf8`): nếu không, in tên hồ sơ tiếng Việt
  ra console cp1252 sẽ làm crash phiên WebSocket (`live_session.py`).
- `.env` đã được thay bằng Gemini API key mới (giá trị key không ghi vào repo);
  file `.env` tiếp tục nằm trong `.gitignore`.
- Nút chạy nhanh `Tutor_Deloy.bat`: kiểm tra cổng 5010, tự mở trình duyệt, server chạy
  cửa sổ thu nhỏ; bấm lại khi server đang chạy thì chỉ mở trình duyệt.

Cách chạy lại:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m uvicorn thirtytutors.main:app --host 127.0.0.1 --port 5010
```

## 2. Vá bảo mật F1 — import backup profile (đã có ở `46bbb14`)

- Validate `profile_id` trong manifest (chỉ ký tự `[A-Za-z0-9_-]`), chặn traversal.
- Mọi entry `voice_enrollment/` trong zip được resolve và bắt buộc nằm trong thư mục
  của profile trước khi xóa/ghi; giới hạn manifest 10 MB, enrollment 1000 file/64 MB.
- `_profile_root()` từ chối id không hợp lệ ở mọi caller.
- Endpoint `POST /api/profiles/import` giới hạn upload 64 MB (413 khi vượt).
- Thêm 3 test hồi quy trong `tests/test_profile_backup.py`.

## 3. Nền giảng viên mới (trang chọn gia sư)

Biến `--tutor-backdrop` trong `thirtytutors/static/UI/styles/avatar_select.css`
(dùng chung cho ô giảng viên và khung xem trước) đổi từ gradient tím neon cũ sang
tông tối trầm navy–indigo–slate, thêm quầng sáng indigo trên đỉnh và ánh teal ở
góc dưới-phải. Tăng version CSS `v4 → v5` ở `avatar_select.html` để phá cache.

Logo chính của hệ thống cũng đổi sang xanh dương cùng đợt: `TutorFlow.svg`
(nền gradient `#3b8bff → #1f66d6`, sóng âm trắng) làm favicon và logo trang
đăng nhập (version `v=2` ở mọi trang), ô brand trên landing đổi sang gradient
xanh + icon trắng (`landing.css` version `v=4`), và icon shortcut
`Tutor_Deloy.ico` ở thư mục gốc vẽ theo logo mới (gán cho shortcut Desktop
`Tutor_Deloy`). File favicon `.ico` của ứng dụng desktop vẫn giữ nguyên.

## 4. Widget hỗ trợ học viên (góc phải dưới) — xem spec 15

- File mới: `thirtytutors/static/UI/styles/support_widget.css`,
  `thirtytutors/static/UI/scripts/supportWidget.js`; gắn ở template gốc
  `thirtytutors/static/UI/index.html` nên có mặt trên mọi trang.
- Cố ý **không** phải chatbot AI: 5 câu hỏi FAQ viết sẵn (mic, mật khẩu, gia sư không
  trả lời, xem lại bài học, đổi gia sư) + khối liên hệ lấy từ `GET /api/support`
  (Zalo/email/số điện thoại/giờ hỗ trợ, chỉ hiện khi có dữ liệu). Không gọi Gemini,
  không thêm endpoint, dữ liệu động render bằng `textContent`.
- Nút mở: nền xanh dương gradient (`#3b8bff → #1f66d6`), icon SVG bong bóng chat nét
  mảnh kèm chữ "Hỗ trợ".
- Tự ẩn ở các trang `/support`, `/login`, `/admin/accounts`, `/blog/manage`,
  `/quiz-mode`, `/game-test-*`; trên `/learn` tự ẩn khi #connectionDot ở trạng thái
  `connected` (buổi học đang chạy) để không che nút mic.

## 5. Nội dung blog

Blog (bảng `blog_posts`) trên dữ liệu Windows trước đó trống. Đã bổ sung 7 bài
published (tác giả admin), gồm 4 bài khôi phục từ bản backup Ubuntu và 3 bài viết mới:

Khôi phục từ bản Ubuntu:

- `15-phut-moi-ngay-luyen-noi` — 15 phút mỗi ngày: khởi đầu luyện nói tiếng Anh không áp lực
- `mic-khong-nhan-giong-5-buoc-kiem-tra` — Mic không nhận giọng? 5 bước kiểm tra trước khi vào lớp
- `noi-sai-van-hon-im-lang` — Nói sai vẫn hơn im lặng: học tiếng Anh qua hội thoại
- `chon-giong-gia-su-va-ho-so-hoc-phu-hop` — Chọn giọng gia sư và hồ sơ học phù hợp với bạn

Viết mới:

- `luyen-noi-theo-tinh-huong-tu-quan-ca-phe-den-san-bay` — Luyện nói theo tình huống: từ quán cà phê đến sân bay
- `sau-moi-buoi-hoc-on-tap-tu-vung-loi-sai-va-quiz-trong-tutorflow` — Sau mỗi buổi học: ôn tập từ vựng, lỗi sai và quiz trong TutorFlow
- `chua-biet-bat-dau-tu-dau-hay-lam-khao-sat-dau-vao-truoc-buoi-dau-tien` — Chưa biết bắt đầu từ đâu? Hãy làm khảo sát đầu vào trước buổi đầu tiên

Toàn văn 7 bài được xuất ra `blog-posts-archive-2026-12-11.md` trong cùng thư mục spec
để lưu cùng repo. Bản vận hành chính vẫn là dữ liệu trong app (quản lý tại
`/blog/manage`); sửa bài trong app xong cần xuất lại file lưu trữ này.

## 6. Kiểm chứng đã chạy trong đợt phát triển này

- `pytest tests/test_profile_backup.py` — 14 passed (gồm 3 test bảo mật mới).
- `pytest tests/test_routes_api.py tests/test_speech_detection.py tests/test_auth.py` — 82 passed.
- `pytest tests/test_routes_api.py tests/test_auth.py tests/test_support.py` — 73 passed.
- `pip-audit` trên venv đã cài: không có lỗ hổng dependency đã biết.
- Bandit: 28 findings, gồm 1 HIGH giả dương tính (SHA1 đặt tên thư mục mic) và các
  mức thấp đã rà soát thủ công; finding MEDIUM về SQL động ở blog là giả dương tính
  (mệnh đề tĩnh, giá trị bind tham số).

## 7. Cố ý KHÔNG nằm trong git

Các mục sau chỉ tồn tại trên máy chạy, được `.gitignore` chặn và không được commit:
`.env` (Gemini API key), thư mục `certs/` (khóa riêng mkcert), `.venv/`, dữ liệu học
trong thư mục dữ liệu của ứng dụng (hồ sơ, `memory.db`, assets đã tải), và các file
backup/tarball của máy chủ. Đã kiểm chứng toàn bộ lịch sử git không chứa `.env`,
`certs/` hay API key bị hardcode.

## 8. Tồn đọng đã biết (chưa xử lý trong đợt này)

- Rotate/thu hồi Gemini API key cũ còn nằm trong file backup tarball của máy chủ;
  cất khóa CA mkcert ở nơi kín đáo, không chia sẻ thư mục backup.
- Repo GitHub hiện ở chế độ public trong khi tài liệu deploy vẫn có thông tin hạ tầng
  nội bộ (đã ẩn IP thật) — cân nhắc chuyển repo sang private nếu không chủ ý công khai.
- Chưa thêm HTTP security headers (CSP, X-Frame-Options…) và chưa chống CSV formula
  injection ở export học viên (mức thấp, chỉ admin dùng).
- Bộ máy updater vẫn tải asset từ upstream mà không kiểm checksum — tiếp tục không
  dùng "Update & Relaunch" cho bản đồ án như README đã cảnh báo.
