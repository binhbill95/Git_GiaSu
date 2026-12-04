# 12. Đặc tả kiểm thử

## Test harness hiện có

- Pytest config ở `pyproject.toml`; `tests/conftest.py` tạo data directory cô lập và khởi tạo SQLite cho mỗi test.
- Langfuse env keys bị xóa trong fixture để test không gọi dịch vụ thật.
- Speaker backend được mock qua seam; unit test không cần tải model thật.
- Test module hiện có: build config, desktop, observability, memory, Live session routing, profile backup, quizzes, retry, speech detection, API routes, profile store và tutor tools.

## Kiểm thử chấp nhận quan trọng

### Profile và persistence

- JSON write/backup/restore/corruption recovery không mất profile.
- Profile deletion dọn conversations, profile state và voice enrollment.
- Startup migration idempotent và giữ lại state cũ.
- Test không chạm `platformdirs` data path thật.

### Conversation và Live session

- Không có conversation được tạo ngầm khi profile chưa chọn language.
- WebSocket từ chối init message sai shape/thiếu conversation; khi server thiếu `GEMINI_API_KEY`, trả lỗi yêu cầu liên hệ quản trị viên.
- Conversation chỉ được truy cập dưới profile sở hữu.
- Resumption handle chỉ dùng khi config identity phù hợp; lỗi server không trở thành “session resumed”.
- Turn transcript ghi đúng role/sequence; retry và stalled-session path không nhân đôi dữ liệu sai.

### Quiz

- Quiz lưu payload khi bắt đầu và đáp án từng item; có thể resume phần chưa xong.
- Fill-blank blanks khớp `correct_answers`; word bank/schema phù hợp với client.
- Review range, deduplication và spaced repetition dùng dữ liệu đã ghi.
- Quiz review không bị tính như quiz dạy lần đầu trong stats.

### Hands-free

- Enrollment theo profile/mic; khác mic không dùng nhầm embedding.
- Threshold và silence behavior đúng; chưa enrolled không chặn push-to-talk.
- Model/verifier lỗi theo behavior đã công bố, có log/status, không tạo trạng thái thành công giả.

### Backup và privacy

- Export/import giữ profile state, conversations, quizzes và enrollment; import cùng ID replace theo contract.
- Langfuse disabled/error không chặn session; test không dùng credentials thật.
- Không assert hoặc in API key/transcript thật trong test output.
- Dùng khóa giả qua biến môi trường trong test; xác minh API profile và backup không làm lộ key legacy hay server key.

## Manual checks

- Mở landing/onboarding/profiles/language selection trên browser target.
- Kiểm tra microphone permission, push-to-talk, audio playback, transcript và avatar rendering.
- Kiểm tra hands-free calibration/enrollment trên microphone thật.
- Kiểm tra reconnect dưới mạng gián đoạn và với API key/quota/API lỗi.
- Kiểm tra backup download/upload qua browser và thực hiện restore chỉ trên dữ liệu test.

## Báo cáo test

Ghi ngày/commit, lệnh chính xác, pass/fail/skip và các luồng manual chưa chạy. Không ghi “full test passed” nếu chỉ chạy subset; không ghi manual audio/UI là đạt khi chưa thực hiện.
