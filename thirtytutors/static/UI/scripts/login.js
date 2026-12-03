const loginForm = document.getElementById('loginForm');
const loginError = document.getElementById('loginError');
const bootstrapNote = document.getElementById('bootstrapNote');
const LOGIN_DESTINATIONS = new Set([
  '/learn',
  '/get-started',
  '/avatar-select',
  '/profiles',
  '/handsfree-setup',
  '/quiz-mode',
  '/game-test-scene',
  '/game-test-room-inspect',
  '/admin/accounts',
]);

function safeLoginDestination(value) {
  if (!value) return '';
  try {
    const destination = new URL(value, window.location.origin);
    if (destination.origin !== window.location.origin
      || !LOGIN_DESTINATIONS.has(destination.pathname)
      || destination.hash) return '';
    return `${destination.pathname}${destination.search}`;
  } catch (error) {
    return '';
  }
}

fetch('/api/auth/status')
  .then((response) => response.json())
  .then((status) => {
    if (status.bootstrap_required) {
      bootstrapNote.textContent =
        'Chưa có quản trị viên. Hãy chạy `python -m thirtytutors.auth_cli create-admin` trong PowerShell tại máy chủ để tạo tài khoản đầu tiên.';
      bootstrapNote.hidden = false;
    }
  })
  .catch(() => {});

loginForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const button = loginForm.querySelector('button');
  button.disabled = true;
  loginError.hidden = true;

  try {
    const response = await fetch('/api/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: document.getElementById('username').value,
        password: document.getElementById('password').value,
      }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || 'Không thể đăng nhập.');

    const accountResponse = await fetch('/api/auth/me');
    const { account, profiles } = await accountResponse.json();
    const savedProfileId = localStorage.getItem('tutorProfileId');
    const profile = profiles.find((item) => item.id === savedProfileId) || profiles[0];
    if (profile) localStorage.setItem('tutorProfileId', profile.id);
    else localStorage.removeItem('tutorProfileId');

    const requested = new URLSearchParams(location.search).get('next') || '';
    const next = safeLoginDestination(requested);
    location.assign(next || (profile ? '/landing' : account.role === 'admin' ? '/admin/accounts' : '/login'));
  } catch (error) {
    loginError.textContent = error.message || 'Không thể đăng nhập.';
    loginError.hidden = false;
  } finally {
    button.disabled = false;
  }
});
