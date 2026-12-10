const adminName = document.getElementById('adminName');
const logoutButton = document.getElementById('logoutButton');

const statLearners = document.getElementById('statLearners');
const statEditors = document.getElementById('statEditors');
const statAdmins = document.getElementById('statAdmins');
const statProfiles = document.getElementById('statProfiles');
const statActive = document.getElementById('statActive');

const createForm = document.getElementById('createAccountForm');
const createButton = document.getElementById('createButton');
const createMessage = document.getElementById('createMessage');
const displayName = document.getElementById('displayName');
const newUsername = document.getElementById('newUsername');
const newPassword = document.getElementById('newPassword');
const newRole = document.getElementById('newRole');

const importForm = document.getElementById('importForm');
const importFile = document.getElementById('importFile');
const importFileName = document.getElementById('importFileName');
const importButton = document.getElementById('importButton');
const importMessage = document.getElementById('importMessage');
const importResults = document.getElementById('importResults');

const searchInput = document.getElementById('searchInput');
const roleFilter = document.getElementById('roleFilter');
const accountRows = document.getElementById('accountRows');
const accountCount = document.getElementById('accountCount');
const accountsMessage = document.getElementById('accountsMessage');

const resetDialog = document.getElementById('resetDialog');
const resetForm = document.getElementById('resetForm');
const resetLearnerName = document.getElementById('resetLearnerName');
const resetPassword = document.getElementById('resetPassword');
const resetMessage = document.getElementById('resetMessage');
const resetSubmit = document.getElementById('resetSubmit');
const resetCancel = document.getElementById('resetCancel');
const resetCancelTop = document.getElementById('resetCancelTop');

let accounts = [];
let resetAccount = null;

function el(tag, className) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  return node;
}

function showMessage(element, message, type) {
  element.textContent = message || '';
  element.classList.toggle('is-error', type === 'error');
  element.classList.toggle('is-success', type === 'success');
}

function setBusy(button, busy) {
  if (busy) {
    if (!button.dataset.label) button.dataset.label = button.textContent;
    button.disabled = true;
    button.textContent = 'Đang xử lý...';
  } else {
    button.disabled = false;
    if (button.dataset.label) button.textContent = button.dataset.label;
  }
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const contentType = response.headers.get('content-type') || '';
  const payload = contentType.includes('application/json')
    ? await response.json()
    : await response.text();
  if (!response.ok) {
    const detail = payload && typeof payload === 'object' ? payload.detail : payload;
    throw new Error(detail || `Yêu cầu thất bại (${response.status}).`);
  }
  return payload;
}

function formatDate(value) {
  if (!value) return '—';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat('vi-VN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).format(date);
}

function formatBytes(bytes) {
  if (!Number.isFinite(bytes)) return '';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function initials(name) {
  const parts = String(name || '').trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return '?';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
}

function roleMeta(role) {
  if (role === 'admin') {
    return { label: 'Quản trị viên', badge: 'badge-admin', avatar: 'admin' };
  }
  if (role === 'editor') {
    return { label: 'Biên tập viên', badge: 'badge-editor', avatar: 'editor' };
  }
  return { label: 'Học viên', badge: 'badge-learner', avatar: '' };
}

function renderStats() {
  const learners = accounts.filter((account) => account.role === 'learner');
  const editors = accounts.filter((account) => account.role === 'editor');
  const admins = accounts.filter((account) => account.role === 'admin');
  const profileIds = new Set();
  for (const account of accounts) {
    for (const profile of account.profiles || []) profileIds.add(profile.id);
  }
  statLearners.textContent = String(learners.length);
  statEditors.textContent = String(editors.length);
  statAdmins.textContent = String(admins.length);
  statProfiles.textContent = String(profileIds.size);
  statActive.textContent = String(accounts.filter((account) => account.active).length);
}

function matchesFilters(account) {
  const role = roleFilter.value;
  if (role !== 'all' && account.role !== role) return false;
  const term = searchInput.value.trim().toLowerCase();
  if (!term) return true;
  const haystack = [
    account.display_name,
    account.username,
    ...(account.profiles || []).map((profile) => profile.name),
  ]
    .join(' ')
    .toLowerCase();
  return haystack.includes(term);
}

function openReset(account) {
  if (resetDialog.open) return;
  resetAccount = account;
  resetForm.reset();
  showMessage(resetMessage, '');
  resetLearnerName.textContent = `${account.display_name} (@${account.username})`;
  if (typeof resetDialog.showModal === 'function') {
    resetDialog.showModal();
  } else {
    resetDialog.setAttribute('open', '');
  }
  resetPassword.focus();
}

function closeReset() {
  if (resetDialog.open && typeof resetDialog.close === 'function') {
    resetDialog.close();
  } else {
    resetDialog.removeAttribute('open');
  }
  resetAccount = null;
}

function renderAccounts() {
  const filtered = accounts.filter(matchesFilters);
  accountRows.replaceChildren();
  accountCount.textContent = `Hiển thị ${filtered.length} / ${accounts.length} tài khoản`;

  if (!filtered.length) {
    const row = el('tr', 'empty-row');
    const cell = el('td');
    cell.colSpan = 6;
    cell.textContent = 'Không tìm thấy tài khoản phù hợp.';
    row.append(cell);
    accountRows.append(row);
    return;
  }

  for (const account of filtered) {
    const isAdmin = account.role === 'admin';
    const role = roleMeta(account.role);
    const row = el('tr');

    const learnerCell = el('td');
    const learner = el('div', 'learner-cell');
    const avatar = el('div', `avatar${role.avatar ? ` ${role.avatar}` : ''}`);
    avatar.textContent = initials(account.display_name);
    avatar.setAttribute('aria-hidden', 'true');
    const meta = el('div', 'learner-meta');
    const name = el('strong');
    name.textContent = account.display_name || account.username;
    const roleText = el('span');
    roleText.textContent = role.label;
    meta.append(name, roleText);
    learner.append(avatar, meta);
    learnerCell.append(learner);

    const usernameCell = el('td', 'username');
    usernameCell.textContent = `@${account.username}`;

    const profileCell = el('td');
    const profileList = el('div', 'profile-list');
    if (account.profiles && account.profiles.length) {
      for (const profile of account.profiles) {
        const chip = el('span', 'chip');
        chip.textContent = profile.name;
        chip.title = profile.name;
        profileList.append(chip);
      }
    } else {
      const emptyChip = el('span', 'chip empty');
      emptyChip.textContent = 'Chưa có hồ sơ';
      profileList.append(emptyChip);
    }
    profileCell.append(profileList);

    const createdCell = el('td');
    createdCell.textContent = formatDate(account.created_at);

    const statusCell = el('td');
    const statusStack = el('div', 'status-stack');
    const activeBadge = el('span', `badge ${account.active ? 'badge-active' : 'badge-inactive'}`);
    activeBadge.textContent = account.active ? 'Hoạt động' : 'Tạm khóa';
    const roleBadge = el('span', `badge ${role.badge}`);
    roleBadge.textContent = role.label;
    statusStack.append(activeBadge, roleBadge);
    statusCell.append(statusStack);

    const actionsCell = el('td', 'actions-col');
    if (isAdmin) {
      const disabled = el('span', 'muted');
      disabled.textContent = '—';
      actionsCell.append(disabled);
    } else {
      const button = el('button', 'btn btn-ghost btn-sm');
      button.type = 'button';
      button.textContent = 'Đặt lại mật khẩu';
      button.addEventListener('click', () => openReset(account));
      actionsCell.append(button);
    }

    row.append(learnerCell, usernameCell, profileCell, createdCell, statusCell, actionsCell);
    accountRows.append(row);
  }
}

async function loadAccounts() {
  try {
    const payload = await requestJson('/api/admin/accounts');
    accounts = Array.isArray(payload.accounts) ? payload.accounts : [];
    renderStats();
    renderAccounts();
    showMessage(accountsMessage, '');
  } catch (error) {
    showMessage(accountsMessage, error.message, 'error');
  }
}

async function loadCurrentAccount() {
  try {
    const payload = await requestJson('/api/auth/me');
    adminName.textContent = payload.account.display_name || payload.account.username;
  } catch (error) {
    if (error.message.toLowerCase().includes('unauthorized') || error.message.includes('401')) {
      location.assign('/login');
    }
  }
}

function renderImportResults(results) {
  importResults.replaceChildren();
  if (!Array.isArray(results) || !results.length) {
    importResults.hidden = true;
    return;
  }
  const list = el('ul', 'result-list');
  for (const item of results) {
    const entry = el('li', 'result-item');
    const status = el('span', `result-status ${item.status}`);
    status.textContent = item.status === 'created' ? 'Đã tạo' : 'Lỗi';
    const detail = el('span', 'result-detail');
    const heading = el('strong');
    heading.textContent = `Dòng ${item.row}: @${item.username || '(trống)'}`;
    detail.append(heading);
    if (item.status === 'created') {
      detail.append(document.createTextNode(' đã được tạo.'));
    } else {
      detail.append(document.createTextNode(` — ${item.error || 'Không thể tạo.'}`));
    }
    entry.append(status, detail);
    list.append(entry);
  }
  importResults.append(list);
  importResults.hidden = false;
}

createForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  setBusy(createButton, true);
  showMessage(createMessage, '');
  try {
    const result = await requestJson('/api/admin/accounts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        display_name: displayName.value.trim(),
        username: newUsername.value.trim(),
        password: newPassword.value,
        role: newRole.value,
      }),
    });
    createForm.reset();
    showMessage(
      createMessage,
      `Đã tạo @${result.account.username} (${roleMeta(result.account.role).label.toLowerCase()}) và hồ sơ "${result.profile.name}".`,
      'success'
    );
    await loadAccounts();
  } catch (error) {
    showMessage(createMessage, error.message, 'error');
  } finally {
    setBusy(createButton, false);
  }
});

importFile.addEventListener('change', () => {
  const file = importFile.files[0];
  importFileName.textContent = file ? `${file.name} (${formatBytes(file.size)})` : 'Chưa chọn tệp';
});

importForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const file = importFile.files[0];
  if (!file) {
    showMessage(importMessage, 'Vui lòng chọn tệp CSV trước khi import.', 'error');
    return;
  }
  setBusy(importButton, true);
  showMessage(importMessage, 'Đang import học viên...');
  importResults.hidden = true;
  importResults.replaceChildren();
  const formData = new FormData();
  formData.append('file', file);
  try {
    const result = await requestJson('/api/admin/accounts/import', {
      method: 'POST',
      body: formData,
    });
    const failed = Number(result.failed) || 0;
    const created = Number(result.created) || 0;
    const total = Number(result.total) || 0;
    const type = failed ? (created ? '' : 'error') : 'success';
    const suffix = failed ? ` ${failed} dòng lỗi.` : '';
    showMessage(importMessage, `Đã tạo ${created}/${total} học viên.${suffix}`, type);
    renderImportResults(result.results);
    importFile.value = '';
    importFileName.textContent = 'Chưa chọn tệp';
    await loadAccounts();
  } catch (error) {
    showMessage(importMessage, error.message, 'error');
  } finally {
    setBusy(importButton, false);
  }
});

resetForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (!resetAccount) return;
  const username = resetAccount.username;
  setBusy(resetSubmit, true);
  showMessage(resetMessage, '');
  try {
    await requestJson(`/api/admin/accounts/${encodeURIComponent(resetAccount.id)}/password`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: resetPassword.value }),
    });
    closeReset();
    showMessage(accountsMessage, `Đã đặt lại mật khẩu cho @${username}.`, 'success');
  } catch (error) {
    showMessage(resetMessage, error.message, 'error');
  } finally {
    setBusy(resetSubmit, false);
  }
});

resetCancel.addEventListener('click', closeReset);
resetCancelTop.addEventListener('click', closeReset);
resetDialog.addEventListener('click', (event) => {
  if (event.target === resetDialog) closeReset();
});
resetDialog.addEventListener('close', () => {
  resetAccount = null;
});

searchInput.addEventListener('input', renderAccounts);
roleFilter.addEventListener('change', renderAccounts);

logoutButton.addEventListener('click', async () => {
  logoutButton.disabled = true;
  try {
    await fetch('/api/auth/logout', { method: 'POST' });
  } finally {
    localStorage.removeItem('tutorProfileId');
    location.assign('/login');
  }
});

loadCurrentAccount();
loadAccounts();
