# 8. Đặc tả AI và audio

## Nhà cung cấp và dữ liệu

- Server dùng khóa Gemini chung qua biến môi trường `GEMINI_API_KEY`; browser và profile không nhận key.
- Chủ server chịu trách nhiệm chi phí và quota của các phiên Gemini trên instance.
- Gemini Live API nhận audio/text cần thiết để xử lý hội thoại và gửi audio/transcript/tool events về ứng dụng.
- Summary sử dụng model text riêng theo `constants.SUMMARY_MODEL`.
- Langfuse tracing mặc định tắt; bật bằng key môi trường hoặc profile. Lỗi tracing được cô lập để không làm hỏng logic học.
- Speaker verification chạy local với Resemblyzer; enrollment lưu embedding cục bộ, theo profile và microphone.

## System instruction

`tutor_instructions.py` kết hợp:

1. Persona/kịch bản từ `scenarios/`.
2. Ngôn ngữ, tên learner/tutor và difficulty.
3. Quy tắc sửa lỗi, dạy vocabulary, conversation flow và mood.
4. Summary, vocabulary đã dạy và trouble spots khi có.
5. Guardrails ở cuối prompt.

Prompt hiện hướng tutor dạy từ mới, sửa lỗi, dùng quiz theo tiến trình và tránh tự khép bài. Đây là hành vi model được hướng dẫn, không phải logic có thể bảo đảm tuyệt đối; test cần xác minh các phần có thể kiểm tra bằng schema/backend.

## Model tools

- `set_mood`: enum mood giới hạn; UI dùng để đổi biểu cảm avatar.
- `start_quiz`: quiz items có schema rõ, hai dạng `multiple_choice` và `fill_blank_dragdrop`; server lưu payload và client render quiz.
- Không bổ sung tool có quyền tùy ý lên filesystem, SQLite hay profile store.
- Validation phía server vẫn cần thiết dù prompt/schema có yêu cầu dữ liệu đúng.

## Reconnect và memory

- Session resumption dùng handle gắn với cấu hình conversation.
- Khi handle không dùng được hoặc cấu hình đổi, server mở session mới và có thể thêm rolling summary, vocabulary đã dạy và review terms.
- Model/API có thể từ chối, hết quota, timeout hoặc trả transcript không khớp hoàn toàn với audio; UI phải nêu lỗi/trạng thái thực tế, không bịa fallback result.
- Hiện model allowlist có một model Live; dù code hỗ trợ lựa chọn fallback khi có model khác, không được mô tả như có fallback khả dụng nếu danh sách chỉ có một lựa chọn.

## Hands-free

- Browser gửi PCM audio windows; server kiểm tra silence và similarity nếu profile đã enroll cho đúng mic.
- Nếu chưa enroll cho mic hiện tại, audio gate không áp dụng.
- Khi verifier lỗi, code hiện fail-open và log lỗi để không làm mất phiên học. Đây là quyết định behavior nhạy cảm; thay đổi sang fail-closed cần yêu cầu rõ, UX/error path và test riêng.
- Không tải raw enrollment audio lên Gemini; chỉ audio hội thoại được gửi theo luồng Live API.
