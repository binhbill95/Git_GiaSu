# 14. Deploy — Kiến trúc và quy trình triển khai (as-built)

Tài liệu này ghi lại cấu hình triển khai **thực tế** đã thực hiện trên VM Ubuntu để truy cập TutorFlow từ Windows qua HTTPS và dùng microphone, kèm sơ đồ kiến trúc đã deploy và các bước triển khai lại từ đầu. Đây là ghi chú vận hành của môi trường thử nghiệm, không phải yêu cầu kiến trúc multi-user trong `13-target-architecture.md`.

Ngày ghi nhận: 2026-12-04. Trạng thái theo quy ước của `README.md`: **Hiện có**, **Chưa xác minh**, **Đề xuất**.

## 14.0 Kiến trúc đã deploy

```text
┌──────────────────────────────────────────────────────────────┐
│ Windows client (Chrome/Edge)                                  │
│   https://192.168.2.87:8000                                   │
│   ├─ Trust Root CA mkcert đã cài (Trusted Root)               │
│   ├─ getUserMedia() microphone (secure context)               │
│   └─ WSS /ws/session (audio/transcript)                       │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTPS 8000 + WSS (UFW allow 8000/tcp)
┌───────────────────────────▼──────────────────────────────────┐
│ VM Ubuntu 22.04 — hostname: TutorFlow                         │
│   LAN: 192.168.2.87   Tailscale: 100.126.145.68               │
│                                                              │
│   Uvicorn 0.0.0.0:8000 (TLS cert mkcert)                      │
│    └─ FastAPI thirtytutors.main:app                          │
│        ├─ auth middleware        (memory.db: accounts/session)│
│        ├─ routes_pages           /, /login, /learn, /support │
│        ├─ routes_auth            /api/auth/*, /api/admin/*    │
│        ├─ routes_api             /api/profiles, /api/*        │
│        └─ live_session           /ws/session (Gemini relay)   │
│                                                              │
│   Data: ~/.local/share/ThirtyTutors                          │
│    ├─ profiles.json, memory.db                                │
│    ├─ assets/{avatar,voices,photos,marketing}                 │
│    └─ voice_enrollment/                                       │
│                                                              │
│   certs/ (mkcert CA + leaf)        [gitignored]               │
│   .env  GEMINI_API_KEY             [gitignored]               │
└───────────────────────────┬──────────────────────────────────┘
                            │ outbound HTTPS/WSS
┌───────────────────────────▼──────────────────────────────────┐
│ Gemini API (Google)                                          │
│   ├─ Live: gemini-3.8-live (hội thoại giọng nói realtime)     │
│   └─ Text: tóm tắt/ghi chú (SUMMARY_MODEL)                    │
└──────────────────────────────────────────────────────────────┘
```

Luồng thay thế không cần cài Root CA (xem 14.9):

```text
Windows ── ssh -L 8001:127.0.0.1:8001 ──> VM Uvicorn HTTP 127.0.0.1:8001
Windows mở http://localhost:8001  (localhost = secure context, mic OK)
```

Ghi chú kiến trúc:

- TLS kết thúc trực tiếp tại Uvicorn, **không có reverse proxy** trong bản thử nghiệm này.
- Uvicorn bind `0.0.0.0` để Windows truy cập LAN; UFW chỉ mở 8000 (và 8080 tạm thời để tải CA).
- Xác thực là tài khoản cục bộ (admin/learner) lưu trong `memory.db`, không phải dịch vụ multi-tenant.
- Gemini key chỉ nằm ở `.env` phía server; browser không nhận key.
- WSS được chọn theo `location.protocol` trong `websocket.js`.

## 14.1 Môi trường

| Hạng mục | Giá trị |
|---|---|
| OS | Ubuntu 22.04.5 LTS |
| Python hệ thống | 3.10.12 (không đủ điều kiện `requires-python >=3.11`) |
| Python dùng cho app | 3.12.16, cài bằng `uv python install 3.12` |
| Virtualenv | `.venv/` tại thư mục repo |
| Dependency | `uv pip install -e ".[dev]"` với torch bản CPU |
| Extra thủ công | `webrtcvad-wheels`, `resemblyzer --no-deps` |
| Repo | `/home/adminbinh/Git_GiaSu` |
| Hostname máy chủ | `TutorFlow` (đổi từ `posquanan` bằng `hostnamectl`) |
| Tài nguyên avatar/giọng nói | **Chưa tải** (`thirtytutors setup` chưa chạy) |

Cài đặt:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.12
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[dev]" \
  --extra-index-url https://download.pytorch.org/whl/cpu
uv pip install --python .venv/bin/python webrtcvad-wheels
uv pip install --python .venv/bin/python --no-deps resemblyzer
```

## 14.2 Cấu hình Gemini

- File `.env` tại thư mục repo chứa `GEMINI_API_KEY`; `.env` đã nằm trong `.gitignore`.
- `/api/app-info` trả `gemini_configured: true` khi đã nạp key.
- **Hiện có:** key đã kiểm tra hợp lệ; gọi được `gemini-3.5-flash-lite`.
- **Hiện có:** kết nối Gemini Live `gemini-3.8-live` thành công; test audio trực tiếp sinh 103.682 byte audio và transcript “Hello, I'm happy to help you learn!”.
- `SUMMARY_MODEL` hiện là `gemini-3.1-flash-lite`; tại thời điểm kiểm tra model này trả `503 UNAVAILABLE` (quá tải tạm thời). **Đề xuất:** đổi sang `gemini-3.5-flash-lite` nếu lỗi 503 lặp lại.

## 14.3 Chạy server

Bind ra LAN và bật TLS trực tiếp bằng Uvicorn:

```bash
.venv/bin/python -m uvicorn thirtytutors.main:app \
  --host 0.0.0.0 --port 8000 \
  --ssl-keyfile certs/tutorflow.key \
  --ssl-certfile certs/tutorflow.crt
```

- URL LAN: `https://192.168.2.87:8000`
- URL Tailscale (nếu dùng): `https://posquanan.tail6efc3c.ts.net:8000`
- Bind `0.0.0.0` chỉ dùng cho môi trường thử nghiệm; đã có đăng nhập cục bộ (admin/learner) nhưng chưa phải RBAC/multi-tenant công khai.

### Firewall (UFW)

VM bật UFW (`ENABLED=yes`) và mặc định chặn cổng chưa mở. Cần chạy bằng `sudo`:

```bash
sudo ufw allow 8000/tcp comment 'TutorFlow HTTPS'
sudo ufw allow 8080/tcp comment 'TutorFlow CA download (tam thoi)'
sudo ufw reload
sudo ufw status verbose
```

Hoặc dùng script tiện dụng: `sudo bash /tmp/open_tutorflow_ports.sh`.

- Chỉ mở 8080 trong lúc tải CA; tắt server CA và đóng cổng sau khi cài xong:
  `sudo ufw delete allow 8080/tcp`.
- Nếu vẫn không truy cập được, kiểm tra Windows và VM có cùng subnet/VLAN, và thử qua Tailscale IP `https://100.126.145.68:8000` (cần thêm IP này vào SAN của cert).

## 14.4 HTTPS bằng CA nội bộ (mkcert)

- Công cụ: `mkcert v1.4.4`, đặt tại `~/.local/bin/mkcert`.
- `CAROOT=/home/adminbinh/Git_GiaSu/certs`.
- CA: `certs/rootCA.pem` (public) và `certs/rootCA-key.pem` (private).
- Leaf: `certs/tutorflow.crt` + `certs/tutorflow.key`.
- SAN: `DNS:posquanan.tail6efc3c.ts.net`, `DNS:localhost`, `IP:192.168.2.87`, `IP:127.0.0.1`.
- Hiệu lực: 2026-12-03 → 2029-03-03.
- Thư mục `certs/` đã thêm vào `.gitignore` vì chứa private key.

Tạo lại chứng chỉ:

```bash
export CAROOT=/home/adminbinh/Git_GiaSu/certs
~/.local/bin/mkcert -install
~/.local/bin/mkcert -cert-file certs/tutorflow.crt -key-file certs/tutorflow.key \
  192.168.2.87 posquanan.tail6efc3c.ts.net localhost 127.0.0.1
```

Cài CA trên Windows để trình duyệt tin cậy và cho phép `getUserMedia()`:

1. Tải `http://192.168.2.87:8080/rootCA.pem` (server tải CA tạm thời).
2. Chuột phải → **Install Certificate** → **Local Machine** → **Trusted Root Certification Authorities**.
3. Khởi động lại Chrome/Edge, mở `https://192.168.2.87:8000`, cấp quyền micro.

Hoặc bằng PowerShell:

```powershell
# Chỉ user hiện tại (không cần admin, phạm vi hẹp hơn)
Import-Certificate -FilePath .\rootCA.pem -CertStoreLocation Cert:\CurrentUser\Root

# Hoặc toàn máy (cần PowerShell Run as Administrator)
Import-Certificate -FilePath .\rootCA.pem -CertStoreLocation Cert:\LocalMachine\Root
```

### Cảnh báo an toàn khi cài Root CA

- Root CA được tin cậy nghĩa là Windows tin **mọi cert do CA đó ký, cho bất kỳ domain/IP nào**, không riêng IP của VM.
- Rủi ro tập trung ở private key `certs/rootCA-key.pem`. Key bị lộ → kẻ tấn công có thể giả mạo HTTPS của bất kỳ trang nào với máy Windows đã cài CA.
- Chỉ cài CA trên máy Windows thuộc môi trường test tin cậy; ưu tiên `CurrentUser\Root`.
- Không copy/commit/backup `rootCA-key.pem`; giữ quyền `600` trên VM.
- Test xong nên xóa CA khỏi Windows (`certmgr.msc` → Trusted Root → xóa `mkcert adminbinh@posquanan`) và xóa `certs/` trên VM nếu không dùng nữa.
- Không dùng CA mkcert cho production; khi triển khai chính thức cần CA/rotate theo `13-target-architecture.md`.

## 14.5 WebSocket dưới HTTPS

`thirtytutors/static/UI/scripts/websocket.js` trước đây dựng URL cố định `ws://...`, sẽ bị browser chặn là mixed content khi trang chạy HTTPS. Đã sửa để chọn giao thức theo trang:

```js
const wsProtocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
const socket = new WebSocket(`${wsProtocol}//${location.host}/ws/session`);
```

- **Hiện có:** HTTP local vẫn dùng `ws://`; HTTPS dùng `wss://`.
- **Chưa xác minh:** phiên hội thoại thật từ Windows qua `wss://` và microphone (cần smoke test thủ công trên máy Windows).

## 14.6 Kết quả kiểm tra

| Kiểm tra | Kết quả |
|---|---|
| `pytest tests -q` | 266 passed (bản mới có auth/support) |
| `ruff check .` | All checks passed |
| `GET https://192.168.2.87:8000/` | 200 |
| `GET /landing`, `/login` | 200 |
| `GET /api/auth/status` | 200, `bootstrap_required: true` |
| `GET /api/app-info` | 200, `gemini_configured: true` |
| Gemini text (`gemini-3.5-flash-lite`) | OK |
| Gemini Live (`gemini-3.8-live`) | Kết nối OK, tool-call `set_mood`, audio + transcript OK |
| Microphone từ Windows | **Chưa xác minh** |

## 14.7 Giới hạn và lưu ý

- Đã có đăng nhập cục bộ (admin/learner) từ bản đồng bộ mới; vẫn là ứng dụng nội bộ, không phải multi-tenant công khai — không mở cổng 8000 ra Internet.
- Tài nguyên avatar/voice (~450 MB) chưa tải; giao diện avatar 3D có thể thiếu file.
- Server tải CA ở cổng 8080 chỉ để cài trust root; nên tắt sau khi hoàn tất: `kill $(cat /tmp/ca_http.pid)`.
- Chứng chỉ mkcert phù hợp cho thử nghiệm nội bộ; khi triển khai chính thức cần quy trình CA/rotate riêng theo `13-target-architecture.md`.
- Nếu Windows không kết nối được, kiểm tra firewall Ubuntu cho cổng 8000/8080.

## 14.8 Tài nguyên avatar/giọng nói (asset bundle)

- Gói ~450 MB gồm avatar 3D `.glb`, mẫu giọng nói và ảnh; **không phải bộ cài app**.
- Tải **một lần cho máy chủ**, lưu tại `~/.local/share/ThirtyTutors/assets`; mọi client dùng chung.
- Marker phiên bản nằm trong thư mục assets; sau khi tải xong và ghi marker, các lần truy cập sau không tải lại (trừ khi `ASSETS_VERSION` tăng).
- Lần truy cập đầu kích hoạt tải nếu VM chưa chạy `thirtytutors setup`; có thể chủ động tải trước bằng lệnh đó.
- Nguồn: GitHub Release `wiss84/thirtytutors`, tag `assets-v1` (xem `updater.py`, `constants.py`).
- Nếu mỗi lần truy cập đều tải lại: kiểm tra marker không ghi được, tải thất bại giữa chừng, hoặc nhiều instance dùng data dir khác nhau.
- Marketing asset (video/gif trang landing) là gói riêng, version/tag độc lập.

## 14.9 Phương án không cài Root CA: SSH tunnel + localhost

`localhost` là secure context nên micro vẫn hoạt động mà không cần cài CA:

1. Chạy thêm một instance HTTP chỉ trên loopback (ví dụ cổng 8001):

   ```bash
   .venv/bin/python -m uvicorn thirtytutors.main:app --host 127.0.0.1 --port 8001
   ```

2. Trên Windows mở PowerShell:

   ```powershell
   ssh -L 8001:127.0.0.1:8001 adminbinh@192.168.2.87
   ```

3. Mở `http://localhost:8001` trên Windows, cấp quyền micro.

Lưu ý: hai instance cùng dùng chung SQLite/data dir; chỉ nên dùng cho test và tránh ghi đồng thời nặng.

## 14.10 Đổi hostname máy chủ

Đã đổi hostname từ `posquanan` sang `TutorFlow`:

```bash
sudo hostnamectl set-hostname TutorFlow
sudo sed -i 's/^127\.0\.1\.1.*/127.0.1.1 TutorFlow/' /etc/hosts
sudo sed -i 's/^preserve_hostname:.*/preserve_hostname: true/' /etc/cloud/cloud.cfg
```

- `preserve_hostname: true` cần thiết vì VM dùng cloud-init (mặc định `false` sẽ đưa hostname về tên cũ sau reboot).
- Kiểm tra: `hostname` và `hostnamectl` trả `TutorFlow`.
- Tailscale MagicDNS vẫn là `posquanan.tail6efc3c.ts.net` trừ khi đổi riêng bằng `tailscale set --hostname`; cert hiện có SAN `posquanan.tail6efc3c.ts.net` và IP `192.168.2.87`, nên truy cập qua IP vẫn đúng.
- Việc đổi hostname không ảnh hưởng dữ liệu ứng dụng hay tiến trình đang chạy.

## 14.11 Đồng bộ bản mới: đăng nhập cục bộ admin/learner

Bản mới trên `origin/main` (commit `d54443b`, `6c34b0d`) bổ sung tính năng đăng nhập cục bộ:

- Backend: `thirtytutors/auth.py`, `routes_auth.py`, `auth_cli.py`; đăng ký trong `main.py` và middleware xác thực.
- UI: `login.html`, `admin_accounts.html`, `support.html`, `auth.css`, `login.js`, `adminAccounts.js`, `support.js`.
- Dữ liệu auth nằm trong `memory.db` (bảng có migration riêng), không thay thế `profiles.json` hay bảng học tập cũ.
- Vai trò: admin quản lý tài khoản; learner chỉ truy cập hồ sơ/dữ liệu được gán. Admin tạo tài khoản learner trong **Quản lý tài khoản**.
- **Cập nhật deploy:** bỏ yêu cầu loopback cho `PUT /api/support`; admin đã đăng nhập từ Windows/LAN chỉnh được phần hỗ trợ. `can_edit` và route kiểm tra role admin phía server (`_is_admin_request`), có test cho admin/learner/chưa đăng nhập.
- Trang công khai: `/`, `/landing`, `/support`, `/whats-new`; các trang học, API dữ liệu và WebSocket yêu cầu đăng nhập.
- Phiên 12 giờ; mật khẩu băm scrypt; giới hạn 10 lần đăng nhập sai/15 phút.

**Bootstrap quản trị viên đầu tiên** (bắt buộc sau khi cập nhật; `/api/auth/status` trả `bootstrap_required: true` khi chưa có tài khoản):

```bash
cd /home/adminbinh/Git_GiaSu
.venv/bin/python -m thirtytutors.auth_cli create-admin
```

Nhập username, tên hiển thị, mật khẩu (8–128 ký tự) theo lời nhắc. Chỉ tài khoản đầu tiên được tạo bằng lệnh này; các profile cũ được gán cho admin đầu tiên, lịch sử hội thoại/quiz giữ nguyên.

Trạng thái môi trường hiện tại: server bản mới đã chạy, `/api/auth/status` trả `{"bootstrap_required": false}` — **đã tạo tài khoản admin đầu tiên** (username `admin`). Mật khẩu chỉ do người vận hành giữ, không ghi vào spec/repo. Các profile cũ (ví dụ `BB`) đã được gán cho admin.

## 14.12 Quy trình triển khai lại từ đầu

Thứ tự thực hiện trên VM Ubuntu mới:

1. **Clone repo và vào thư mục**

   ```bash
   git clone https://github.com/binhbill95/Git_GiaSu.git
   cd Git_GiaSu
   ```

2. **Cài Python 3.12 bằng uv** (Python hệ thống 3.10 không đủ yêu cầu)

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   export PATH="$HOME/.local/bin:$PATH"
   uv python install 3.12
   uv venv --python 3.12 .venv
   uv pip install --python .venv/bin/python -e ".[dev]" \
     --extra-index-url https://download.pytorch.org/whl/cpu
   uv pip install --python .venv/bin/python webrtcvad-wheels
   uv pip install --python .venv/bin/python --no-deps resemblyzer
   ```

3. **Cấu hình Gemini key** — tạo `.env` (đã gitignore):

   ```dotenv
   GEMINI_API_KEY=...
   ```

4. **Tạo CA và chứng chỉ HTTPS** bằng mkcert

   ```bash
   curl -LsSf -o ~/.local/bin/mkcert \
     https://github.com/FiloSottile/mkcert/releases/download/v1.4.4/mkcert-v1.4.4-linux-amd64
   chmod +x ~/.local/bin/mkcert
   export CAROOT="$PWD/certs"
   ~/.local/bin/mkcert -install
   ~/.local/bin/mkcert -cert-file certs/tutorflow.crt -key-file certs/tutorflow.key \
     192.168.2.87 posquanan.tail6efc3c.ts.net localhost 127.0.0.1
   chmod 600 certs/tutorflow.key
   echo "certs/" >> .gitignore
   ```

5. **Mở firewall** (UFW đang bật)

   ```bash
   sudo ufw allow 8000/tcp comment 'TutorFlow HTTPS'
   sudo ufw allow 8080/tcp comment 'TutorFlow CA download (tam thoi)'
   sudo ufw reload
   ```

6. **Chạy server HTTPS**

   ```bash
   .venv/bin/python -m uvicorn thirtytutors.main:app \
     --host 0.0.0.0 --port 8000 \
     --ssl-keyfile certs/tutorflow.key \
     --ssl-certfile certs/tutorflow.crt
   ```

7. **Cài CA trên Windows** — tải `http://192.168.2.87:8080/rootCA.pem` rồi import vào `CurrentUser\Root` (hoặc `LocalMachine\Root`), khởi động lại Chrome/Edge.

8. **Bootstrap admin đầu tiên** (bắt buộc với bản có auth)

   ```bash
   .venv/bin/python -m thirtytutors.auth_cli create-admin
   ```

9. **Tải asset avatar/giọng nói** (một lần, ~450MB)

   ```bash
   .venv/bin/thirtytutors setup
   ```

   Nếu bỏ qua bước này, lần truy cập đầu sẽ tự tải qua overlay và ghi marker sau khi xong.

10. **Kiểm tra**

    ```bash
    .venv/bin/pytest tests -q
    .venv/bin/ruff check .
    curl -sk -o /dev/null -w '%{http_code}\n' https://192.168.2.87:8000/
    curl -sk https://192.168.2.87:8000/api/auth/status
    ```

## 14.13 Quy trình cập nhật code mới (giữ thay đổi deploy)

Khi remote có commit mới (đã từng gặp `forced update`, local commit cũ bị thay thế):

```bash
cd /home/adminbinh/Git_GiaSu
cp Spec-Driven-Development-ThirtyTutors/14-deploy.md /tmp/14-deploy.md.bak
git diff > /tmp/tutorflow_local_changes.patch
git stash push -u -m "local deploy changes"
git fetch --all --prune
git reset --hard origin/main
git stash pop
```

Sau khi cập nhật:

1. Kiểm tra conflict ở `Spec-Driven-Development-ThirtyTutors/`, `.gitignore`, `websocket.js`.
2. Chạy lại `pytest tests -q` và `ruff check .`.
3. Restart Uvicorn (kill PID cũ, chạy lại lệnh ở bước 6).
4. Nếu bản mới thêm tính năng auth và chưa có tài khoản, chạy lại bước 8.
5. Cập nhật tài liệu `14-deploy.md` nếu URL, cổng, cert hoặc quy trình thay đổi.

### Checklist trạng thái deploy hiện tại

| Hạng mục | Trạng thái |
|---|---|
| Repo | `origin/main` @ `6c34b0d` |
| Hostname | `TutorFlow` |
| TLS | mkcert, `https://192.168.2.87:8000` |
| Firewall | UFW mở 8000 (+8080 tạm) |
| Gemini | key hợp lệ, Live API OK |
| Auth | đã bootstrap admin (username `admin`), `/api/auth/status` → `bootstrap_required:false` |
| Assets | **chưa tải** |
| Tests | 266 passed, ruff sạch |
