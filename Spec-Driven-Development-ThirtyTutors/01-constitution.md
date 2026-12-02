# 1. Hiến chương kỹ thuật — TutorFlow

## Công nghệ hiện hành

- Python 3.11+; CI hiện chạy Python 3.11, 3.12 và 3.13.
- Backend: FastAPI, Uvicorn và WebSocket.
- UI: HTML/Jinja2, CSS và JavaScript trong `thirtytutors/static/UI`; không phải React SPA.
- AI: `google-genai`, Gemini Live API cho hội thoại và Gemini text model cho tóm tắt.
- Dữ liệu: JSON cho hồ sơ; SQLite cho hội thoại, transcript, trạng thái học tập và quiz.
- Voice verification: Resemblyzer/PyTorch chạy cục bộ; reference embedding lưu trên máy.
- Package/dependency chuẩn: `pyproject.toml`; test: pytest; lint: Ruff.

## Ranh giới kiến trúc

```text
Browser / desktop WebView
  → FastAPI page routes + /api/*
  → /ws/session
  → profile store (profiles.json) / SQLite (memory.db)
  → Google Gemini API bằng `GEMINI_API_KEY` chỉ có ở server (khi có phiên hoặc cần tóm tắt)
  → tùy chọn: Langfuse tracing nếu người dùng cấu hình
```

Module chính:

- `routes_pages.py`: trang HTML.
- `routes_api.py`: cấu hình, profile, conversation, backup, stats, voice setup và update APIs.
- `live_session.py`: WebSocket relay, kết nối Gemini, audio/transcript, tool calls và reconnect.
- `profiles_store.py`: hồ sơ JSON và Gemini client dùng khóa server-side.
- `memory.py`, `quizzes.py`, `stats.py`: lưu trữ và tổng hợp học tập.
- `speech_detection/`: speaker enrollment và verification cục bộ.
- `tutor_instructions.py`, `tutor_tools.py`, `scenarios/`: prompt, tool schema và bối cảnh role-play.

## Nguyên tắc bất biến

- Đây là ứng dụng local-first, một người dùng trên máy; profile không phải tài khoản đăng nhập hay ranh giới phân quyền.
- Gemini key được cấu hình ở server qua `GEMINI_API_KEY`; không nhận key từ browser/profile, không trả key qua API hoặc backup. Chủ server chịu quota/chi phí provider.
- App backend relay audio/text tới Google khi dùng Gemini; không có dịch vụ TutorFlow hosted riêng. Tracing Langfuse là tùy chọn và phải được cấu hình.
- Không để model truy cập database, filesystem hoặc gọi hàm tùy ý. Chỉ xử lý các tool được khai báo rõ như `set_mood` và `start_quiz`.
- Không làm mất hồ sơ, lịch sử, tiến độ, quiz hoặc voice enrollment hiện có khi cập nhật/migrate/import.
- Lưu dữ liệu tăng trưởng cao (turns, quiz) theo từng bản ghi trong SQLite; lưu profile bằng thao tác atomic và có backup.
- Xử lý audio/embedding của hands-free trên máy; voice enrollment được phân biệt theo profile và microphone.
- Test không được đọc/ghi vào thư mục dữ liệu thật của người dùng; dùng fixture cô lập.
- Không đưa API key, Langfuse secret, transcript thật hoặc dữ liệu cá nhân vào logs, fixtures hay tài liệu.

## Definition of done cho thay đổi

1. Yêu cầu và tiêu chí chấp nhận phù hợp với hành vi thực tế, có nêu phần chưa rõ.
2. Luồng dữ liệu, lỗi, loading/empty state và tác động lên profile/conversation được cập nhật đồng bộ.
3. Test liên quan đạt; nếu cần thao tác thật với Gemini/audio/UI thì ghi rõ phần kiểm thử thủ công chưa chạy.
4. Không để lỗi phụ trợ (ví dụ tracing/update check) giả dạng thành một phiên học thành công hay làm gián đoạn phiên không liên quan.
5. Tài liệu liên quan được cập nhật sau khi implementation đã được xác minh.
