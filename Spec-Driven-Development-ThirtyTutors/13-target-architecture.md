# 13. Kiến trúc mục tiêu — triển khai multi-user nội bộ

**Trạng thái:** định hướng tương lai, chưa được implementation hiện tại đáp ứng.
**Mục tiêu:** phát triển TutorFlow thành web app học tiếng Anh 1:1, nhiều người dùng truy cập từ máy Windows tới một server Ubuntu nội bộ.

## Kiến trúc triển khai hiện tại (phiên bản đồ án đã deploy)

- **Web App**: gồm `Admin` và `Student` (học viên/admin).
- **SQLite Database**: gồm `Users`, `Lessons`, `Quiz Results`, `Learning History`.
- **Ubuntu VM**: chạy `Web Application`.
- **Proxmox**: backup VM hàng ngày (`Daily VM Backup`).

```text
Web App
 ├─ Admin
 └─ Student

SQLite Database
 ├─ Users
 ├─ Lessons
 ├─ Quiz Results
 └─ Learning History

Ubuntu VM
 └─ Web Application

Proxmox
 └─ Daily VM Backup
```

- Kiến trúc này đã triển khai cho phiên bản đồ án: web app được deploy lên Ubuntu Server và kết nối từ máy Windows tới webapp thành công.

## Yêu cầu đã xác nhận

- Server chạy trên VM Ubuntu nội bộ; không cần desktop GUI trên server.
- Người học truy cập từ browser trên máy client.
- Chỉ truy cập qua hostname/domain nội bộ dùng HTTPS với CA nội bộ được các client tin cậy; không chủ đích public Internet.
- Browser trên client xin quyền microphone; audio đi qua WSS tới app server rồi tới Gemini theo tính năng đã chọn.
- Mỗi người dùng có tài khoản/hồ sơ và kết quả học riêng; người dùng này không đọc hoặc sửa dữ liệu của người khác.
- Gemini API key do chủ hệ thống quản lý ở server; người học không cần nhập key. Chủ hệ thống chấp nhận quota/chi phí provider cho mục đích trải nghiệm đồ án.
- Lịch sử, cấu hình và kết quả cần tồn tại bền vững trên server sau khi app/VM khởi động lại.

## Ý tưởng tính năng: Khảo sát đầu vào và hồ sơ học viên

**Trạng thái:** ý tưởng được lưu cho lần phát triển sau; chưa có trong webapp hiện tại.

Trước khi đề xuất lộ trình, ứng dụng hướng dẫn học viên qua một cuộc khảo sát hội thoại:

- Chỉ hỏi một câu mỗi lượt, bằng giọng điệu thân thiện như gia sư; hỏi tiếp để làm rõ câu trả lời khi cần.
- Thu thập trình độ tiếng Anh hiện tại, mục tiêu, nghề nghiệp/lĩnh vực, mức tự tin giao tiếp, thời gian học mỗi ngày, kỹ năng muốn cải thiện nhất và các tình huống thực tế thường dùng tiếng Anh.
- Chưa tạo bài học trong lúc khảo sát; sau khi hoàn tất, tổng hợp hồ sơ học viên cá nhân hóa gồm điểm mạnh, điểm cần cải thiện, tình huống sử dụng và đề xuất lộ trình ở mức khái quát.
- Chưa tạo kế hoạch học chi tiết ở bước đánh giá này.
- Hồ sơ cần gắn với đúng học viên để có thể cá nhân hóa lộ trình về sau; khi chuyển sang multi-user, phải áp dụng ownership/authentication ở phần trên.

Định dạng JSON mong muốn theo yêu cầu ban đầu:

```json
{
  "trinh*do": "",
  "muc*tieu": "",
  "nghe*nghiep": "",
  "muc*do*tu*tin": "",
  "thoi*gian*hoc": "",
  "diem*manh": [],
  "diem*can*cai*thien": [],
  "tinh*huong*thuc*te": [],
  "de*xuat*lo*trinh": ""
}
```

## Ranh giới triển khai mong muốn

```text
Browser của người học (Windows)
  ├─ HTTPS: trang, API và đăng nhập
  ├─ getUserMedia(): microphone cục bộ sau khi người dùng cấp quyền
  └─ WSS: audio/transcript/session events
       ↓
Hostname nội bộ + CA nội bộ
       ↓
Reverse proxy TLS (Caddy/Nginx hoặc lựa chọn đã được xác nhận)
       ↓ HTTPS/WSS nội bộ
FastAPI/Uvicorn trên Ubuntu, chỉ bind loopback
  ├─ xác thực người dùng và kiểm tra quyền sở hữu dữ liệu
  ├─ dữ liệu profile/conversation/quiz được phân tách theo account
  └─ outbound HTTPS tới Gemini API
```

Proxy cần hỗ trợ WebSocket upgrade. Frontend hiện dựng URL WebSocket bằng `ws://` cố định; trước khi chạy sau HTTPS cần đổi sang `wss://` khi `location.protocol` là HTTPS, đồng thời giữ `ws://` cho môi trường HTTP local/test nếu còn cần.

## Authentication và ownership

- Profile hiện tại không phải account; target phải có danh tính đăng nhập độc lập với profile học.
- Mọi endpoint HTTP, export/import, resource ID và WebSocket session cần kiểm tra user đã xác thực và quyền sở hữu resource phía server.
- Không dựa vào `profile_id` do browser gửi làm bằng chứng quyền truy cập.
- Không trả Gemini API key, password hash, session secret hay dữ liệu nhạy cảm trong API response/log.
- Browser chỉ gọi ứng dụng nội bộ; browser không gọi Gemini trực tiếp và không được nhận Gemini key qua HTML, JavaScript, API response, WebSocket payload hay local storage.
- Thiết kế cần quy định account provisioning, logout/session expiry, đổi/quên mật khẩu hoặc identity provider, và hành vi admin. Cơ chế cụ thể chưa được chọn.

## Hồ sơ, kết quả và key

- Conversation, transcript, summary, từ cần ôn, quiz, stats/milestones và backup phải thuộc account/profile đúng.
- User A không được truy xuất hoặc sửa dữ liệu user B khi thay ID trên request, URL, WebSocket init hay payload quiz.
- Gemini key thuộc vận hành server, không thuộc profile người học. Chỉ backend cần key để kết nối provider; ứng dụng phải quản lý secret ở server-side configuration/secret store và có quy trình rotate/revoke.
- Backend cần một lớp gọi Gemini tập trung để giữ key ở server, áp dụng giới hạn sử dụng/quota và log usage theo account mà không ghi secret hoặc nội dung nhạy cảm không cần thiết.
- Chính sách lưu/xóa transcript, audio, embeddings, backups, logs và tracing phải được xác nhận trước khi mở cho nhiều người.

## HTTPS và CA nội bộ

- Dùng hostname nội bộ ổn định; certificate phải khớp hostname và được Windows clients tin cậy qua CA nội bộ.
- Cần quy trình cài trust root vào client, gia hạn/rotate certificate và xử lý thiết bị không được quản lý.
- Không dựa vào HTTP truy cập bằng IP cho luồng microphone: browser chỉ cho phép `getUserMedia()` trong secure context (ngoại lệ là localhost trên chính client).
- Uvicorn không nên được mở trực tiếp ra LAN/public; chỉ reverse proxy nhận kết nối người dùng. Firewall chỉ cho phép subnet/VPN dự kiến.
- Gemini key chỉ được cấp cho service backend qua cấu hình/secret store của Ubuntu; không commit vào source, spec, image, repo cá nhân hay unit file có quyền đọc rộng.

## Vận hành và dữ liệu

- Ubuntu service account có data directory riêng với quyền filesystem tối thiểu; SQLite/DB và backup đặt trên persistent storage.
- Có backup/restore định kỳ, kiểm tra khả năng khôi phục và quy trình migration tương thích dữ liệu hiện có.
- Update/restart/open-folder endpoints phải được xem xét lại: trong server mode chúng tác động lên Ubuntu host, không phải máy browser.
- Cần kiểm tra giới hạn tài nguyên, số phiên đồng thời, quota Gemini, rate limiting và lỗi khi model/API/network unavailable.
- Audio từ microphone client tới server và server tới Gemini phải được mô tả minh bạch cho người học; voice verification chạy trên server nếu giữ backend hiện tại, không còn là xử lý trên cùng máy với microphone.

## Kiểm thử bắt buộc trước khi mở cho người dùng

- Test account login/logout, session expiry và mọi route có/không có quyền.
- Test ownership xuyên HTTP, WebSocket, export/import và các thao tác quiz; thử ID của account khác phải bị từ chối.
- Test API response/log không làm lộ key hoặc password.
- Test browser bundle/API/WebSocket không chứa Gemini key; test backend vẫn kết nối provider khi key cấu hình đúng và trả lỗi rõ khi key thiếu/không hợp lệ.
- Test hai người dùng hoạt động đồng thời và không lẫn profile, conversation, transcript, quiz, backup.
- Smoke test Ubuntu, hostname/CA trust trên Windows, microphone permission, HTTPS, WSS, proxy upgrade và reconnect.
- Test backup/restore và migration trên dữ liệu mẫu; không thử migration phá hủy trên dữ liệu người dùng thật.

## Các quyết định còn mở

1. Authentication: local accounts/password hay tích hợp identity provider nội bộ (ví dụ OIDC/LDAP).
2. Cách lưu/cấp/rotate secret Gemini trên Ubuntu và cách theo dõi quota/cost theo account; key do chủ hệ thống cấp là quyết định đã chốt.
3. Database mục tiêu và cách migrate `profiles.json`/SQLite hiện tại.
4. Vai trò quản trị, đăng ký người dùng, reset credential và hỗ trợ người dùng.
5. Retention/xóa transcript, enrollment, backup; có bật Langfuse hay không.
6. DNS nội bộ, CA phát hành chứng thư, cách phân phối trust root cho client.

Không triển khai các lựa chọn còn mở bằng suy đoán. Trước khi bắt đầu server-mode implementation, chuyển từng quyết định cần thiết thành yêu cầu/tiêu chí chấp nhận cụ thể.
