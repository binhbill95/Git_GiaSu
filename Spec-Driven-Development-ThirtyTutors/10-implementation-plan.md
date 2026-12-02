# 10. Kế hoạch implementation

## Trước khi sửa

1. Xác định story, luồng hiện tại và khác biệt mong muốn.
2. Đọc module sở hữu dữ liệu và route/UI client liên quan; không chỉ sửa prompt hoặc frontend nếu backend contract cũng đổi.
3. Chốt tiêu chí chấp nhận, lỗi, data migration/cleanup và quyền riêng tư.
4. Cập nhật spec liên quan, đánh dấu phần nào là requirement mới thay vì as-built behavior.

## Khi đổi persistence

1. Tìm nguồn dữ liệu chính hiện hành (`profiles.json`, `memory.db`, enrollment files).
2. Lập kế hoạch migration tương thích dữ liệu cũ; migration lặp lại phải an toàn.
3. Bảo toàn profile/conversation/quiz/voice enrollment và backup.
4. Thêm test với `isolated_data_dir`; không chạy test với data directory thật.
5. Kiểm tra import/export round-trip nếu dữ liệu nằm trong profile backup.

## Khi đổi API/UI

1. Cập nhật API route, ownership checks, validation và error response.
2. Cập nhật client script cùng event/payload; với WebSocket, kiểm tra reconnect và đóng phiên.
3. Bổ sung loading, empty, unavailable và failure states.
4. Với microphone/3D/audio, chạy manual smoke trong browser/WebView; chỉ unit test là chưa đủ.

## Khi đổi Gemini/prompt/tool

1. Cập nhật `tutor_instructions.py`, `tutor_tools.py` hoặc scenario module phù hợp.
2. Giữ schema tool hạn chế và validation server-side; không mở quyền truy cập DB/filesystem cho model.
3. Kiểm tra transcript, quiz item shape, resumption, timeout và model unavailable.
4. Nếu tracing thay đổi, test cả tracing off lẫn lỗi tracing; không cần real Langfuse key trong test.

## Xác minh kết thúc

- Chạy test target liên quan; chạy toàn bộ suite khi thay đổi chạm nhiều module.
- Chạy `ruff check .` khi có thay đổi Python.
- Ghi chính xác lệnh và kết quả; phân biệt test automated với kiểm thử thủ công.
- Cập nhật spec sau khi behavior mới đã kiểm chứng.
