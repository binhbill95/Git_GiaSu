# 3. User stories

Các story sau mô tả khả năng hiện hữu, không phải khẳng định rằng mọi điều kiện đã được kiểm thử trên mọi nền tảng.

## US-01 Profile cục bộ

**Là** người học trên máy cá nhân, **tôi muốn** tạo và chọn profile, **để** tách tên, cài đặt và lịch sử học.

**Chấp nhận:** tên profile không rỗng; profile có ID riêng; danh sách profile không cần hiển thị API key; xóa profile dọn conversations, profile state và enrollment liên quan.

## US-02 Dùng Gemini qua server

**Là** người học, **tôi muốn** bắt đầu phiên Gemini mà không tự nhập key, **để** ứng dụng dùng cấu hình Gemini chung do chủ server quản lý.

**Chấp nhận:** server đọc `GEMINI_API_KEY` từ môi trường; thiếu key thì báo liên hệ quản trị viên; profile/API/backup không trả hoặc lưu key mới; không in key trong logs hoặc tài liệu.

## US-03 Tạo conversation

**Là** người học, **tôi muốn** chọn language pair, tutor voice, scenario và difficulty, **để** có một buổi học phù hợp.

**Chấp nhận:** conversation lưu cấu hình độc lập; profile có active conversation; conversation không tự tạo ngầm khi chưa có lựa chọn người dùng.

## US-04 Luyện nói trực tiếp

**Là** người học, **tôi muốn** nói bằng push-to-talk hoặc hands-free, **để** luyện hội thoại bằng giọng nói.

**Chấp nhận:** client/server trao đổi audio qua `/ws/session`; transcript vào/ra và audio tutor được chuyển tiếp; lỗi kết nối được hiển thị thay vì giả thành thành công.

## US-05 Nhớ tiến trình học

**Là** người học, **tôi muốn** lịch sử, summary, từ vựng và lỗi thường gặp được giữ lại, **để** tiếp tục học sau khi đóng hoặc reconnect.

**Chấp nhận:** turns được lưu cục bộ; summary dùng để gieo context khi cần phiên mới; review terms/vocabulary được đưa vào context khi có dữ liệu.

## US-06 Quiz và ôn tập

**Là** người học, **tôi muốn** làm quiz trong buổi học và tự ôn lại quiz cũ, **để** luyện lại từ đã học.

**Chấp nhận:** quiz có thể tiếp tục nếu phiên bị bỏ dở; câu trả lời được ghi nhận theo từng item; Test Yourself lấy item đã ghi trong lịch sử và lọc theo phạm vi thời gian.

## US-07 Hands-free voice enrollment

**Là** người học, **tôi muốn** enroll giọng nói theo microphone, **để** hands-free mode có thể xác minh audio đến từ tôi.

**Chấp nhận:** enrollment và calibration phân biệt mic; reference lưu cục bộ; chưa enroll thì verification gate không chặn audio; model verification lỗi được báo/log theo implementation hiện hành.

## US-08 Backup và khôi phục

**Là** người học, **tôi muốn** export/import một profile, **để** có thể lưu hoặc chuyển lịch sử học.

**Chấp nhận:** gói export bao gồm profile, conversations/quiz, profile state và voice enrollment; import cùng ID thay thế dữ liệu profile đó, không nhân đôi history.

## US-09 Theo dõi tiến độ

**Là** người học, **tôi muốn** xem thống kê theo ngôn ngữ và milestones, **để** nhận biết hoạt động học và từ đã thành thạo.

**Chấp nhận:** thống kê được tính từ dữ liệu local; review quiz được thống kê riêng với quiz do tutor tạo; milestone chỉ thông báo một lần theo ID đã ghi nhận.
