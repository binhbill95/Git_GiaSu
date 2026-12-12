/* Bottom-right support widget: static FAQ chips + contact links from the
   server-wide support settings (GET /api/support). Deliberately NOT an AI
   chat - answers are canned text (no Gemini call, no quota spent, nothing
   to hallucinate), and anything personal is routed to the human admin
   channels. Loaded once from the base template (index.html); hides itself
   on pages where it does not belong and /learn while a lesson session is
   connected (see #connectionDot handling below). All dynamic strings are
   rendered with textContent - contact fields come from support.json, so
   they are never injected as HTML. */
(function () {
  'use strict';

  var HIDE_PATHS = {
    '/support': true,
    '/login': true,
    '/admin/accounts': true,
    '/blog/manage': true,
    '/quiz-mode': true,
    '/game-test-scene': true,
    '/game-test-room-inspect': true,
  };
  if (HIDE_PATHS[window.location.pathname]) return;
  if (document.querySelector('.support-widget-root')) return;

  var FAQS = [
    {
      chip: '🎤 Mic không dùng được?',
      answer:
        'Bạn thử 3 bước sau nhé:\n' +
        '1. Khi trình duyệt hỏi quyền microphone, hãy chọn Cho phép.\n' +
        '2. Vào Settings và chọn đúng mic bạn đang dùng.\n' +
        '3. Nói thử gần mic — nếu vẫn không nhận, hãy chụp màn hình lỗi và gửi admin qua Zalo/email bên dưới.',
    },
    {
      chip: '🔐 Quên mật khẩu?',
      answer:
        'Bạn đổi mật khẩu trong Settings → Account → Change password.\n' +
        'Lưu ý: TutorFlow hiện chưa có khôi phục mật khẩu tự động. Nếu quên hẳn mật khẩu, hãy liên hệ quản trị viên qua Zalo/email — admin sẽ đặt lại mật khẩu và các phiên đăng nhập cũ sẽ bị thu hồi.',
    },
    {
      chip: '🤖 Gia sư không trả lời?',
      answer:
        'Bạn thử lần lượt:\n' +
        '1. Kiểm tra kết nối mạng rồi tải lại trang.\n' +
        '2. Bấm bắt đầu buổi học lại.\n' +
        'Nếu đèn trạng thái model chuyển đỏ/xám, hệ thống AI đang quá tải trong vài phút — chờ một lát rồi thử lại. Các buổi học trước vẫn được lưu bình thường.',
    },
    {
      chip: '📚 Xem lại bài đã học?',
      answer:
        'Bạn xem lại bài đã học ở trang hồ sơ/hội thoại. TutorFlow lưu sẵn từ vựng và lỗi cần ôn sau mỗi buổi; bạn cũng xuất ghi chú ra Word trong Settings. Muốn học cách ôn hiệu quả, xem thêm các bài hướng dẫn ở mục Blog.',
    },
    {
      chip: '👤 Đổi gia sư/giọng nói?',
      answer:
        'Bạn vào trang chọn gia sư để đổi avatar, giọng nói và ngôn ngữ muốn luyện. Mỗi hồ sơ học có thể chọn gia sư khác nhau — nghe thử giọng mẫu trước khi chọn nhé.',
    },
  ];

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function init() {
    if (document.querySelector('.support-widget-root')) return;

    var root = el('div', 'support-widget-root');

    var panel = el('section', 'support-widget-panel');
    panel.hidden = true;
    panel.setAttribute('aria-label', 'Hỗ trợ TutorFlow');

    var header = el('div', 'support-widget-header');
    header.appendChild(el('strong', '', 'Hỗ trợ TutorFlow'));
    var closeBtn = el('button', 'support-widget-close', '✕');
    closeBtn.type = 'button';
    closeBtn.setAttribute('aria-label', 'Đóng');
    header.appendChild(closeBtn);
    panel.appendChild(header);

    var messages = el('div', 'support-widget-messages');
    messages.setAttribute('aria-live', 'polite');
    var greeting = el(
      'div', 'support-widget-msg-bot',
      'Chào bạn! Bấm một câu hỏi bên dưới, hoặc liên hệ hỗ trợ ở phần dưới nếu cần người giúp trực tiếp.',
    );
    messages.appendChild(greeting);
    panel.appendChild(messages);

    var contacts = el('div', 'support-widget-contacts');
    contacts.hidden = true;
    panel.appendChild(contacts);

    var chips = el('div', 'support-widget-chips');
    FAQS.forEach(function (faq) {
      var chip = el('button', 'support-widget-chip', faq.chip);
      chip.type = 'button';
      chip.addEventListener('click', function () {
        messages.appendChild(el('div', 'support-widget-msg-user', faq.chip));
        messages.appendChild(el('div', 'support-widget-msg-bot', faq.answer));
        messages.scrollTop = messages.scrollHeight;
      });
      chips.appendChild(chip);
    });
    panel.appendChild(chips);

    var footerLink = el('a', 'support-widget-footer-link', 'Trang hỗ trợ đầy đủ →');
    footerLink.href = '/support';
    panel.appendChild(footerLink);

    var fab = el('button', 'support-widget-fab');
    /* Static inline SVG (message-circle with dots) - no user data, so
       innerHTML here is safe; all dynamic strings elsewhere use textContent. */
    fab.innerHTML =
      '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>' +
      '<circle cx="8" cy="11.5" r="1" fill="currentColor" stroke="none"/>' +
      '<circle cx="12" cy="11.5" r="1" fill="currentColor" stroke="none"/>' +
      '<circle cx="16" cy="11.5" r="1" fill="currentColor" stroke="none"/></svg>';
    fab.appendChild(el('span', '', 'Hỗ trợ'));
    fab.type = 'button';
    fab.setAttribute('aria-label', 'Mở hỗ trợ');
    fab.setAttribute('aria-expanded', 'false');

    root.appendChild(panel);
    root.appendChild(fab);
    document.body.appendChild(root);

    var supportLoaded = false;

    function loadSupport() {
      if (supportLoaded) return;
      supportLoaded = true;
      fetch('/api/support', { headers: { Accept: 'application/json' } })
        .then(function (resp) { return resp.ok ? resp.json() : null; })
        .then(function (data) {
          /* GET /api/support wraps fields: {support: {message, zalo_url, ...}, can_edit} */
          var info = data && data.support ? data.support : data;
          if (!info) return;
          if (info.message) greeting.textContent = info.message;
          renderContacts(info);
        })
        .catch(function () {
          /* FAQ still works without contacts; nothing else to show. */
        });
    }

    function renderContacts(info) {
      var rows = [];
      if (info.zalo_url) {
        var zalo = el('a', 'support-widget-contact', '💬 Nhắn Zalo hỗ trợ');
        zalo.href = info.zalo_url;
        zalo.target = '_blank';
        zalo.rel = 'noopener noreferrer';
        rows.push(zalo);
      }
      if (info.email) {
        var mail = el('a', 'support-widget-contact', '✉ ' + info.email);
        mail.href = 'mailto:' + info.email;
        rows.push(mail);
      }
      if (info.phone) {
        var tel = el('a', 'support-widget-contact', '☎ ' + info.phone);
        tel.href = 'tel:' + info.phone.replace(/[\s().-]/g, '');
        rows.push(tel);
      }
      if (info.hours) {
        rows.push(el('div', 'support-widget-contact support-widget-contact-hours', '🕐 Giờ hỗ trợ: ' + info.hours));
      }
      rows.forEach(function (row) { contacts.appendChild(row); });
      contacts.hidden = rows.length === 0;
    }

    function setOpen(open) {
      panel.hidden = !open;
      fab.setAttribute('aria-expanded', String(open));
      if (open) loadSupport();
    }

    fab.addEventListener('click', function () { setOpen(panel.hidden); });
    closeBtn.addEventListener('click', function () { setOpen(false); });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && !panel.hidden) setOpen(false);
    });
    document.addEventListener('click', function (event) {
      if (!panel.hidden && !root.contains(event.target)) setOpen(false);
    });

    /* On /learn, hide while a lesson session is connected so the widget
       never covers the mic controls. transcript.js drives #connectionDot's
       class ('connected' while the session websocket is up). */
    var dot = document.getElementById('connectionDot');
    if (dot) {
      var applyLiveState = function () {
        var live = dot.classList.contains('connected');
        root.classList.toggle('support-widget-hidden', live);
        if (live) setOpen(false);
      };
      new MutationObserver(applyLiveState).observe(dot, { attributes: true, attributeFilter: ['class'] });
      applyLiveState();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
