# 4. Đặc tả chức năng

## 4.1 Profile và dữ liệu local

- Profile được lưu trong `profiles.json` dưới OS-managed per-user data directory.
- Khi đọc profile bị lỗi JSON, store thử phục hồi từ `profiles.json.bak`; ghi profile dùng file tạm và atomic replace.
- Profile chứa tên, cài đặt ngôn ngữ mặc định, microphone/calibration, backup và tùy chọn tracing theo implementation; Gemini key thuộc cấu hình server, không thuộc profile.
- Xóa profile xóa conversations, profile state và voice enrollment của profile đó.
- Tài khoản admin/learner và session được lưu trong `memory.db`; quan hệ account-profile là ranh giới ownership được kiểm tra server-side, còn profile ID riêng lẻ không phải thông tin xác thực.

## 4.2 Conversation

- Một profile có thể có nhiều conversations.
- Mỗi conversation giữ cấu hình voice, native/target language, model, scenario và difficulty riêng.
- Tạo conversation đặt nó làm active; đổi active conversation phải trỏ tới conversation thuộc profile đó.
- Xóa conversation dọn state liên quan theo các module memory/quiz hiện hành và chọn active conversation còn lại nếu có.
- Conversation được lưu trong SQLite `memory.db`; transcript không bị tự cắt theo giới hạn số turns.

## 4.3 Phiên Gemini Live

1. Browser kết nối WebSocket `/ws/session` và gửi message đầu tiên `type=init`.
2. Server xác định profile/conversation và dùng `GEMINI_API_KEY` cấu hình ở server.
3. Nếu có resumption handle phù hợp cấu hình, thử resume; nếu handle/config không còn dùng được thì tạo phiên mới và có thể gieo summary/vocabulary.
4. Audio client được chuyển tới Gemini; audio/transcript/tool events được chuyển về browser.
5. Khi hoàn tất turn, transcript được ghi vào local store; summarization cập nhật theo ngưỡng/điểm flush hiện hành.
6. Khi network/API đóng phiên, server thử reconnect theo logic hiện hành và báo trạng thái; không hứa resume luôn thành công.

- Nếu server chưa cấu hình key, khởi tạo session trả lỗi yêu cầu liên hệ quản trị viên.

## 4.4 Push-to-talk và hands-free

- Push-to-talk gửi `start_turn`, nhiều `audio_chunk`, rồi `turn_complete`.
- Hands-free gửi `handsfree_start`, các `handsfree_chunk`, rồi `handsfree_stop`; server chia dữ liệu thành cửa sổ audio và có thể chạy speaker verification.
- Enrollment lưu reference embedding theo profile và mic key đã hash để làm tên thư mục.
- Calibration bao gồm ngưỡng im lặng và similarity threshold theo mic.
- Trong khi quiz đang mở, input giọng nói bị gate để không đồng thời gửi audio vào tutor.
- Nếu enrollment chưa có cho microphone hiện tại, verification trả về trạng thái không áp dụng và audio được chuyển theo luồng hiện tại; nếu verifier ném lỗi, implementation hiện fail-open và ghi lỗi. Đây là hành vi cần giữ rõ khi thay đổi vì nó ảnh hưởng trade-off giữa khả năng dùng và lọc người nói.

## 4.5 Tutor instruction và scenarios

- Shared tutoring behavior/difficulty/guardrails được lắp từ `tutor_instructions.py`.
- Scenario template được registry trong `scenarios/`; hiện có free learning, restaurant, cafe, airport, directions và letters/numbers.
- Tutor có tool `set_mood` và `start_quiz`; schema quiz định nghĩa hai loại item: multiple choice và fill-blank drag/drop.
- Không để scenario file tạo bộ quy tắc chung trùng lặp; source hiện tách prompt chung và prompt bối cảnh.

## 4.6 Quiz và Test Yourself

- Quiz do tutor tạo được lưu ngay khi bắt đầu; câu trả lời được ghi từng item để có thể resume.
- Quiz session có trạng thái in-progress, completed hoặc skipped theo các luồng hiện hành.
- Test Yourself dùng quiz items đã ghi, hỗ trợ range `all`, `today`, `week`, `month`; không gọi tutor để tạo nội dung mới.
- Theo implementation, review candidates dựa trên vocab mistakes và trạng thái review; quiz review được thống kê tách khỏi quiz dạy lần đầu.

## 4.7 Notes, stats và backup

- Conversation notes gồm vocabulary/mistakes và lesson log; có thể tải DOCX.
- Profile stats tổng hợp conversations, turns, vocab mastered, review candidates và quiz results theo target language.
- Auto-backup được kiểm tra khi app khởi tạo profile, không phải lịch hệ điều hành chạy khi app tắt.
- Export zip gồm manifest JSON và voice enrollment; import cùng profile ID thay thế profile/conversation dữ liệu đó.
- Không khôi phục backup từ nguồn không tin cậy; validate archive/manifest trước khi mở rộng định dạng import.

## 4.8 Update và assets

- Core avatar/voice/photo assets và marketing assets tải riêng khỏi package, vào thư mục dữ liệu OS.
- Version marker của core assets và marketing assets độc lập.
- Trang Settings có endpoint kiểm tra/cập nhật assets, app và release notes theo implementation hiện có.
- Core assets cần cho trải nghiệm tutor đầy đủ; marketing assets chỉ phục vụ landing page và có thể thiếu mà không chặn phần học.

## 4.9 Support và liên hệ hỗ trợ

- Mục Support có thể mở từ thanh điều hướng chung, kể cả khi chưa chọn profile.
- Trang Support hiển thị lời nhắn, link Zalo, email, số điện thoại và giờ hỗ trợ nếu quản trị viên đã cấu hình.
- Thông tin liên hệ dùng chung cho một instance và được lưu trong `support.json` tại OS-managed data directory, độc lập với dữ liệu profile học viên.
- Trang Support và `GET /api/support` cho phép khách chưa đăng nhập xem thông tin liên hệ; lưu cấu hình cần admin đã đăng nhập và request loopback từ máy chạy TutorFlow.
- Auth account là local; không có đăng ký công khai, đồng bộ cloud, hoặc khẳng định hỗ trợ triển khai thành dịch vụ Internet multi-tenant.
- URL Zalo chỉ chấp nhận HTTP/HTTPS; email, số điện thoại và nội dung được validate trước khi lưu, và frontend render text thay vì HTML tùy ý.
