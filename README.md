# TutorFlow

**Đồ án xây dựng gia sư AI luyện giao tiếp bằng giọng nói, có avatar 3D và ghi nhớ tiến trình học.**

![Logo TutorFlow](thirtytutors/static/TutorFlow.svg)

README này mô tả **phiên bản TutorFlow đã được tùy chỉnh cho đồ án**, không phải danh sách tính năng hay hướng dẫn phát hành của dự án ThirtyTutors ban đầu. Vì lý do tương thích, tên package Python và lệnh chạy hiện vẫn là `thirtytutors`.

## Giới thiệu

TutorFlow là ứng dụng web chạy trên máy chủ cục bộ. Người học chọn gia sư, ngôn ngữ, tình huống hoặc chủ đề muốn luyện, rồi thực hành nói qua microphone. Gia sư AI phản hồi bằng giọng nói; avatar 3D hiển thị và đồng bộ khẩu hình trong lúc hội thoại.

Ứng dụng dùng Gemini Live API cho hội thoại thời gian thực. Backend giữ API key và chuyển tiếp nội dung cần thiết tới Gemini; trình duyệt không nhận API key. Hồ sơ, hội thoại và tiến trình học được lưu trong thư mục dữ liệu của ứng dụng.

```text
Microphone trên trình duyệt
        │ âm thanh qua WebSocket
        ▼
FastAPI/Uvicorn chạy trên máy cục bộ
        ├── lưu hồ sơ và tiến trình học
        └── chuyển tiếp hội thoại tới Gemini Live API
```

## Tính năng của phiên bản đồ án

- **Chọn hồ sơ học tập và gia sư:** quản lý hồ sơ cục bộ; chọn avatar, giọng nói và ngôn ngữ cần luyện.
- **Chọn tình huống hoặc chủ đề riêng:** dùng các tình huống có sẵn như quán cà phê, nhà hàng, sân bay và hỏi đường; hoặc nhập chủ đề tùy ý tối đa 160 ký tự.
- **Khảo sát đầu vào:** chọn mức độ tự tin, mục tiêu, kỹ năng muốn tập trung và thời lượng học dự kiến để nhận gợi ý độ khó ban đầu. Đây là gợi ý khởi đầu, chưa phải lộ trình học tự động.
- **Luyện nói thời gian thực:** hội thoại bằng âm thanh qua Gemini Live API, hỗ trợ nhấn để nói và chế độ rảnh tay.
- **Gia sư ảo:** avatar 3D có đồng bộ khẩu hình và biểu cảm theo hội thoại.
- **Ghi nhớ tiến trình:** lưu lịch sử hội thoại, tóm tắt, từ vựng/lỗi cần ôn và ghi chú bài học để dùng lại ở những phiên sau.
- **Quiz và ôn tập:** quiz trong hội thoại, chế độ tự kiểm tra từ các câu hỏi đã lưu, cùng thống kê và cột mốc học tập.
- **Quản lý dữ liệu học:** xuất ghi chú ra Word; sao lưu và khôi phục hồ sơ cùng dữ liệu liên quan.
- **Đăng nhập và phân quyền:** quản trị viên tạo tài khoản học viên; học viên chỉ truy cập hồ sơ và dữ liệu học được gán cho tài khoản đó.
- **Trang Support:** quản trị viên trên máy chạy TutorFlow có thể cấu hình lời nhắn, link Zalo, email, số điện thoại và giờ hỗ trợ. Các liên hệ chưa được điền mặc định.
- **Giao diện TutorFlow:** logo, biểu tượng điều hướng và giao diện sáng được tùy chỉnh cho đồ án.

## Công nghệ

- Python 3.11 trở lên
- FastAPI, Uvicorn và WebSocket
- HTML, CSS, JavaScript và Jinja2
- Gemini Live API
- SQLite và JSON để lưu dữ liệu cục bộ

## Chạy trên Windows

### 1. Chuẩn bị môi trường

Mở PowerShell tại thư mục gốc của repository:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 2. Cấu hình Gemini API key

Tạo file `.env` tại thư mục chạy ứng dụng:

```dotenv
GEMINI_API_KEY=điền_api_key_của_bạn
```

Không chia sẻ file `.env` và không commit API key lên GitHub. Repository đã bỏ qua file này bằng `.gitignore`.

### 3. API AI được tích hợp vào backend như thế nào?

Đồ án gọi Gemini từ **backend Python**, không gọi trực tiếp từ JavaScript trên trình duyệt. Có thể trình bày luồng xử lý với giảng viên như sau:

1. **Cấu hình thông tin xác thực:** đặt `GEMINI_API_KEY` trong `.env`. Khi ứng dụng khởi động, `thirtytutors/observability.py` gọi `load_dotenv()` để nạp biến môi trường. Không ghi key vào mã nguồn, HTML hay JavaScript.
2. **Tạo client ở backend:** `thirtytutors/profiles_store.py` kiểm tra cấu hình và tạo `google.genai.Client` bằng `get_gemini_client()`. Hàm này báo lỗi rõ ràng nếu chưa có key; key không được trả về trình duyệt.
3. **Mở kết nối AI:** `thirtytutors/main.py` đăng ký router trong `thirtytutors/live_session.py`. Khi trình duyệt bắt đầu buổi luyện nói, WebSocket backend tạo Gemini client rồi mở kết nối Gemini Live bằng `client.aio.live.connect(...)`.
4. **Truyền dữ liệu và lưu tiến trình:** backend chuyển tiếp âm thanh/hội thoại giữa WebSocket và Gemini, xử lý phản hồi rồi lưu lượt nói vào dữ liệu hội thoại. `thirtytutors/summarization.py` cũng dùng lại client backend để tạo tóm tắt và ghi chú ôn tập.

```text
Trình duyệt -- âm thanh / WebSocket --> FastAPI backend
                                       ├── GEMINI_API_KEY từ .env
                                       ├── Gemini Live API
                                       └── lưu hội thoại và tiến trình
Trình duyệt <-- phản hồi / WebSocket -- FastAPI backend
```

Khi tích hợp một dịch vụ AI khác, giữ cùng nguyên tắc: lưu khóa trong biến môi trường phía máy chủ; tạo client và gọi dịch vụ trong một module backend; để route/API hiện có gọi module đó; chỉ gửi dữ liệu đầu vào và kết quả cần thiết qua HTTP/WebSocket. Không gửi API key xuống frontend. Bổ sung xử lý lỗi (thiếu key, lỗi xác thực, giới hạn lượt gọi hoặc mất kết nối) và kiểm thử phần cấu hình cùng luồng xử lý. Những điểm bắt đầu để đọc mã: `profiles_store.py` (client/key), `live_session.py` (WebSocket và Gemini Live), `routes_api.py` (API HTTP), `summarization.py` (tác vụ AI nền).

### 4. Cài tài nguyên chạy lần đầu

```powershell
thirtytutors setup
```

Lệnh này cài các thành phần bổ sung cho chế độ rảnh tay và tải tài nguyên avatar/giọng nói cần thiết. Quá trình tải có thể cần vài trăm MB và chỉ cần thực hiện khi thiết lập môi trường mới.

### 5. Tạo quản trị viên đầu tiên

Trước lần chạy đầu tiên sau khi thêm tính năng đăng nhập, tạo tài khoản quản trị ngay trên máy chạy ứng dụng:

```powershell
python -m thirtytutors.auth_cli create-admin
```

Nhập username, tên hiển thị và mật khẩu (8–128 ký tự) theo lời nhắc; mật khẩu không xuất hiện trong lệnh hoặc file cấu hình. Chỉ tài khoản đầu tiên mới được tạo bằng lệnh bootstrap này. Nếu đã có hồ sơ từ phiên bản cũ, chúng được gán cho quản trị viên đầu tiên; lịch sử hội thoại, quiz và tiến trình không bị xóa hay chuyển đổi.

Sau khi đăng nhập, quản trị viên vào **Quản lý tài khoản** để tạo tài khoản học viên. Mỗi tài khoản mới tự có một hồ sơ học tập; vai trò học viên do máy chủ gán và không có tùy chọn đăng ký hoặc tự chọn vai trò công khai. Học viên có thể đổi mật khẩu ở **Settings → Account**; quản trị viên có thể đặt lại mật khẩu học viên. Cả hai thao tác đều thu hồi các phiên cũ.

### 6. Xem nội dung công khai và đăng nhập để học

Khách chưa đăng nhập có thể xem landing page tại `/` (hoặc alias `/landing`), thông tin hỗ trợ `/support` và ghi chú phiên bản `/whats-new`. Nút bắt đầu học yêu cầu đăng nhập; sau đó TutorFlow quay về trang học `/learn`. Onboarding, hồ sơ, cài đặt tài khoản, API dữ liệu học tập và WebSocket vẫn yêu cầu đăng nhập.

### 7. Chạy ứng dụng trong trình duyệt

```powershell
python -m uvicorn thirtytutors.main:app --reload --host 127.0.0.1 --port 8000
```

Mở [http://127.0.0.1:8000](http://127.0.0.1:8000) để xem landing page công khai. Khi bấm bắt đầu học, khách được chuyển qua đăng nhập rồi quay lại `/learn`. Có thể chạy lệnh `thirtytutors` để mở ứng dụng theo chế độ desktop sau khi đã cài đặt tài nguyên.

## Kiểm thử và lint

```powershell
pytest tests -v
ruff check .
```

## Dữ liệu và giới hạn hiện tại

- Trên Windows, dữ liệu ứng dụng thường nằm trong `%LOCALAPPDATA%\ThirtyTutors`; bao gồm hồ sơ, dữ liệu hội thoại và tài nguyên đã tải. Cấu hình Support được lưu riêng trong `support.json`.
- Tài khoản, phiên đăng nhập, giới hạn thử mật khẩu và liên kết tài khoản-hồ sơ nằm trong `memory.db`. Mật khẩu được băm bằng scrypt với salt ngẫu nhiên; cookie phiên chứa token ngẫu nhiên, còn SQLite chỉ lưu SHA-256 của token. Phiên hết hạn sau 12 giờ; 10 lần đăng nhập sai cho cùng username/client trong 15 phút bị chặn tới khi hết cửa sổ đó.
- Các bảng xác thực được tạo bằng migration bổ sung có phiên bản trong `memory.db`. Không thay thế `profiles.json` hoặc các bảng học tập đang có. Khi bootstrap admin lần đầu, profile IDs cũ được liên kết với admin trong `account_profiles`; transcript và quiz tiếp tục giữ nguyên.
- Hệ thống này dành cho bản chạy cục bộ/đồ án, không phải dịch vụ multi-tenant công khai: quản trị viên có thể xem mọi hồ sơ, Gemini API key vẫn dùng chung ở backend, và chưa có xác minh email, tự phục hồi mật khẩu hay xóa tài khoản học viên từ màn hình quản trị. Không mở ứng dụng ra mạng nội bộ hoặc Internet cho người không tin cậy.
- Cấu hình Support chỉ cho phép chỉnh sửa từ tài khoản quản trị viên.
- Cơ chế kiểm tra/cập nhật phiên bản trong mã vẫn dùng tên package và nguồn cập nhật của ThirtyTutors; **không dùng “Update & Relaunch” để cập nhật bản đồ án** cho tới khi cấu hình nguồn phát hành riêng.

## Cấu trúc mã nguồn

```text
thirtytutors/
├── routes_pages.py       # Các trang giao diện
├── routes_api.py         # API hồ sơ, hội thoại và dữ liệu
├── auth.py               # Băm mật khẩu, phiên đăng nhập, ownership và middleware
├── routes_auth.py        # API đăng nhập và quản trị tài khoản
├── auth_cli.py           # Bootstrap quản trị viên đầu tiên
├── live_session.py       # Kết nối WebSocket và Gemini Live API
├── memory.py             # Lịch sử và bộ nhớ hội thoại
├── quizzes.py            # Quiz và dữ liệu ôn tập
├── support.py            # Cấu hình liên hệ hỗ trợ
└── static/UI/            # HTML, CSS, JavaScript và tài nguyên giao diện

tests/                    # Kiểm thử tự động
Spec-Driven-Development-ThirtyTutors/  # Đặc tả của đồ án TutorFlow
```

## Nguồn gốc và giấy phép

TutorFlow là phiên bản đồ án được tùy chỉnh và phát triển dựa trên nền tảng mã nguồn ThirtyTutors. README này tập trung vào chức năng và cách chạy của phiên bản TutorFlow; thông tin giấy phép và thông báo bản quyền gốc được giữ trong file [`LICENSE`](LICENSE).

Required Notice: Copyright 2026 Wissam Metawee (https://github.com/wiss84/thirtytutors)

Giấy phép hiện có là **PolyForm Noncommercial License 1.0.0**. Hãy đọc đầy đủ file `LICENSE` trước khi phân phối hoặc sử dụng mã nguồn; giấy phép này không cấp quyền sử dụng thương mại.
