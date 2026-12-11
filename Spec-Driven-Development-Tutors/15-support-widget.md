# 15 — Widget hỗ trợ học viên (nút chat góc phải dưới)

**Trạng thái:** đã duyệt thiết kế 2026-12-11, đang triển khai.
**Loại thay đổi:** nhỏ — frontend tĩnh, không thêm backend/API/dependency.

## Intent

Học viên đang học mà gặp trục trặc (mic, mật khẩu, gia sư không phản hồi…) phải rời
trang để tìm trang `/support`. Widget cố định góc phải dưới đưa câu trả lời thường gặp
và kênh liên hệ (Zalo/email/điện thoại/giờ hỗ trợ từ cấu hình Support sẵn có) tới ngay
tại chỗ, trên mọi trang học viên.

## Approaches đã cân nhắc

1. **Trợ lý FAQ tĩnh + liên hệ (chọn).** Bấm câu hỏi mẫu → trả lời viết sẵn; liên hệ lấy
   động từ `GET /api/support` (đã public). Không gọi Gemini: không tốn quota chung với
   gia sư giọng nói, không hallucinate, không bề mặt prompt-injection mới.
2. Chatbot Gemini tự do: thông minh hơn nhưng tốn quota key dùng chung, dễ sai hướng
   dẫn, học viên dễ nhầm với gia sư luyện nói chính — loại.
3. Nút liên hệ tối giản: nhanh nhất nhưng không giúp tự xử lý lỗi thường gặp — loại.

## Thiết kế

- File mới: `thirtytutors/static/UI/styles/support_widget.css`,
  `thirtytutors/static/UI/scripts/supportWidget.js`; gắn 1 lần trong template gốc
  `thirtytutors/static/UI/index.html` (mọi trang kế thừa đều có widget).
- Nút bong bóng "Hỗ trợ" cố định dưới-phải (`z-index` dưới các modal overlay hiện có);
  panel 340px (tối đa 92vw), header + lời chào + bong bóng hội thoại + chip câu hỏi +
  khối liên hệ + link "Trang hỗ trợ đầy đủ".
- Ẩn widget theo `location.pathname` trên: `/support`, `/login`, `/admin/accounts`,
  `/blog/manage`, `/quiz-mode`, `/game-test-scene`, `/game-test-room-inspect`.
- Trên `/learn`: tự ẩn khi buổi luyện nói đang kết nối — quan sát class `connected`
  của `#connectionDot` (do `transcript.js` set) bằng `MutationObserver`; đóng panel
  khi bị ẩn giữa chừng.
- FAQ tĩnh gồm 5 câu: mic không dùng được; quên/đổi mật khẩu (nêu rõ chưa có khôi phục
  tự động, liên hệ admin đặt lại); gia sư không trả lời (mạng/quá tải model); xem lại
  bài học, từ vựng cần ôn và xuất ghi chú; đổi gia sư/giọng nói.
- Liên hệ: chỉ render mục có dữ liệu trong `support.json`; fetch lười khi mở panel lần
  đầu; fetch lỗi thì panel vẫn dùng FAQ bình thường, khối liên hệ bị ẩn.
- An toàn: mọi chuỗi động (message/email/phone…) render bằng `textContent`, không
  `innerHTML` với dữ liệu; link Zalo chỉ từ backend đã validate http/https.
- Truy cập: nút có `aria-label`/`aria-expanded`, đóng bằng Esc hoặc click ngoài,
  `prefers-reduced-motion` tắt hiệu ứng chuyển động.

## Global constraints

- Không thêm endpoint backend, không thêm dependency, không gọi Gemini.
- Màu dùng biến theme sẵn có (`--panel`, `--border`, `--accent`, `--text`,…) để hợp
  cả light/dark mode; không tự chế bảng màu mới.
- Không lưu lịch sử chat (đóng panel là mất — chấp nhận được với FAQ tĩnh).

## Review focus

- `support.json` trống toàn bộ → panel vẫn mở được, chỉ còn FAQ + lời chào mặc định.
- `/api/support` lỗi mạng → FAQ vẫn dùng được, không có lỗi console nghiêm trọng.
- Đang mở panel trên `/learn` thì buổi học kết nối (`#connectionDot.connected`) →
  widget tự ẩn kèm đóng panel, không che nút mic.
- Trang không có `#connectionDot` (mọi trang trừ `/learn`) → widget hiện bình thường.
- Màn hình hẹp (mobile): panel không tràn ngang, không che nút bong bóng.

---

# Kế hoạch triển khai

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Widget hỗ trợ FAQ + liên hệ góc phải dưới cho học viên, tái sử dụng cấu hình Support, không backend mới.

**Architecture:** Hai file tĩnh (CSS + JS) gắn ở template gốc `index.html`; JS tự quyết định ẩn/hiện theo pathname và trạng thái kết nối trên `/learn`; dữ liệu liên hệ lấy lười từ `GET /api/support` sẵn có.

**Tech Stack:** HTML/CSS/JS thuần (theo mẫu các script trong `static/UI/scripts/`), FastAPI chỉ phục vụ file tĩnh sẵn có.

**Spec:** `Spec-Driven-Development-Tutors/15-support-widget.md` (file này).

### Task 1: CSS cho widget

**Files:**
- Create: `thirtytutors/static/UI/styles/support_widget.css`

**Interfaces:**
- Consumes: biến theme `--panel`, `--panel-raised`, `--border`, `--text`, `--text-muted`, `--accent`, `--radius-*` (nếu có) từ `base.css`.
- Produces: các class `.support-widget-fab`, `.support-widget-panel`, `.support-widget-header`, `.support-widget-messages`, `.support-widget-msg-user`, `.support-widget-msg-bot`, `.support-widget-chips`, `.support-widget-chip`, `.support-widget-contacts`, `.support-widget-contact`, `.support-widget-footer-link`; trạng thái ẩn qua thuộc tính `hidden` và class `.support-widget-hidden`.

- [ ] Viết CSS: fab cố định `right:20px; bottom:20px`, panel `width:min(340px,92vw)`, `max-height:min(70vh,560px)`, `z-index:40` (dưới modal overlay 60), bong bóng `white-space:pre-line`, media query ≤480px panel sát mép, `@media (prefers-reduced-motion: reduce)` tắt transition.
- [ ] Kiểm tra bằng mắt qua server ở Task 3.

### Task 2: JS cho widget

**Files:**
- Create: `thirtytutors/static/UI/scripts/supportWidget.js`

**Interfaces:**
- Consumes: `GET /api/support` → `{message, zalo_url, email, phone, hours}` (đã có, public read).
- Produces: IIFE tự khởi tạo khi DOM sẵn sàng; hằng `FAQS` gồm 5 phần tử `{id, chip, answer}`; `HIDE_PATHS` = {`/support`,`/login`,`/admin/accounts`,`/blog/manage`,`/quiz-mode`,`/game-test-scene`,`/game-test-room-inspect`}; không export gì ra ngoài (chỉ gắn DOM).

- [ ] Viết JS: guard khởi tạo 1 lần; early-return nếu pathname ∈ HIDE_PATHS; tạo DOM bằng `createElement`/`textContent` (không `innerHTML` với dữ liệu động); nút fab toggle panel + `aria-expanded`; chip FAQ → append bong bóng user (câu hỏi) + bot (đáp án); fetch `/api/support` lười ở lần mở đầu, render khối liên hệ theo mục có dữ liệu (Zalo `target=_blank rel=noopener`, email `mailto:`, phone `tel:`); đóng panel khi Esc/click ngoài; trên `/learn`, `MutationObserver` lên `#connectionDot` — có class `connected` thì ẩn widget (kèm đóng panel), bỏ class thì hiện lại.
- [ ] Kiểm tra cú pháp: `node --check thirtytutors/static/UI/scripts/supportWidget.js` nếu có node, hoặc mở trang qua server và xem console không lỗi.

### Task 3: Gắn vào template gốc + kiểm chứng

**Files:**
- Modify: `thirtytutors/static/UI/index.html` — thêm `<link href="/UI/styles/support_widget.css?v=1">` sau settings.css (dòng 27) và `<script src="/UI/scripts/supportWidget.js?v=1">` sau settings.js (dòng 110).

**Interfaces:**
- Consumes: hai file từ Task 1–2.
- Produces: mọi trang kế thừa `index.html` hiển thị widget; trang tự ẩn theo HIDE_PATHS.

- [ ] Sửa `index.html` đúng 2 vị trí trên.
- [ ] Chạy server (`Tutor_Deloy.bat`), kiểm tra: `GET /` landing thấy nút, `/api/support` 200, file tĩnh mới 200; chạy `pytest tests/test_routes_api.py tests/test_auth.py -q` không regress.
- [ ] Kiểm tra tay trên trình duyệt: landing hiện nút; bấm mở panel, chọn 1 FAQ ra bong bóng; khối liên hệ đúng `support.json` hiện tại; `/support` không thấy widget; trên `/learn` bắt đầu buổi luyện → widget tự ẩn, kết thúc → hiện lại.

### Task 4: Đồng bộ bản chuẩn + GitHub

**Files:**
- Modify: `E:\Git_GiaSu` — chép 2 file mới, `index.html`, và spec này sang `Spec-Driven-Development-Tutors/15-support-widget.md`.

- [ ] Chép file, `git diff` rà soát, commit "Add bottom-right support widget (static FAQ + contact links from /api/support)", `git push origin main`, verify `git ls-remote`.
