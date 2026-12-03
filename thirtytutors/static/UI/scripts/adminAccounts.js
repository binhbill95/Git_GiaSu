const accountRows = document.getElementById('accountRows');
const accountsMessage = document.getElementById('accountsMessage');
const createMessage = document.getElementById('createMessage');

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || 'Yêu cầu thất bại.');
  return data;
}

function showMessage(element, message, isError = false) {
  element.textContent = message;
  element.style.color = isError ? '#b42318' : '';
}

async function loadAccounts() {
  try {
    const { accounts } = await requestJson('/api/admin/accounts');
    accountRows.replaceChildren();
    for (const account of accounts) {
      const row = document.createElement('article');
      row.className = 'account-row';
      const heading = document.createElement('h3');
      heading.textContent = `${account.display_name} (@${account.username})`;
      const detail = document.createElement('p');
      const linkedProfiles = account.profiles.map((profile) => profile.name).join(', ') || 'Chưa có hồ sơ';
      detail.textContent = `${account.role === 'admin' ? 'Quản trị viên' : 'Học viên'} · Hồ sơ: ${linkedProfiles}`;
      row.append(heading, detail);

      if (account.role === 'learner') {
        const form = document.createElement('form');
        const label = document.createElement('label');
        label.textContent = 'Mật khẩu mới (ít nhất 8 ký tự)';
        const password = document.createElement('input');
        password.type = 'password';
        password.minLength = 8;
        password.maxLength = 128;
        password.required = true;
        password.autocomplete = 'new-password';
        label.append(password);
        const button = document.createElement('button');
        button.type = 'submit';
        button.textContent = 'Đặt lại mật khẩu';
        form.append(label, button);
        form.addEventListener('submit', async (event) => {
          event.preventDefault();
          button.disabled = true;
          try {
            await requestJson(`/api/admin/accounts/${encodeURIComponent(account.id)}/password`, {
              method: 'PUT',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ password: password.value }),
            });
            password.value = '';
            showMessage(accountsMessage, `Đã đặt lại mật khẩu cho @${account.username}.`);
          } catch (error) {
            showMessage(accountsMessage, error.message, true);
          } finally {
            button.disabled = false;
          }
        });
        row.append(form);
      }
      accountRows.append(row);
    }
    showMessage(accountsMessage, '');
  } catch (error) {
    showMessage(accountsMessage, error.message, true);
  }
}

document.getElementById('createAccountForm').addEventListener('submit', async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = form.querySelector('button');
  button.disabled = true;
  try {
    const result = await requestJson('/api/admin/accounts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        display_name: document.getElementById('displayName').value,
        username: document.getElementById('newUsername').value,
        password: document.getElementById('newPassword').value,
      }),
    });
    form.reset();
    showMessage(createMessage, `Đã tạo tài khoản @${result.account.username} và hồ sơ học tập.`);
    await loadAccounts();
  } catch (error) {
    showMessage(createMessage, error.message, true);
  } finally {
    button.disabled = false;
  }
});

document.getElementById('logoutButton').addEventListener('click', async () => {
  await fetch('/api/auth/logout', { method: 'POST' });
  localStorage.removeItem('tutorProfileId');
  location.assign('/login');
});

loadAccounts();
