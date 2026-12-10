const adminName = document.getElementById('adminName');
const logoutButton = document.getElementById('logoutButton');
const accountsNavLink = document.getElementById('accountsNavLink');

const newPostButton = document.getElementById('newPostButton');
const postSearch = document.getElementById('postSearch');
const postStatusFilter = document.getElementById('postStatusFilter');
const postList = document.getElementById('postList');
const postCount = document.getElementById('postCount');
const listMessage = document.getElementById('listMessage');

const postForm = document.getElementById('postForm');
const postId = document.getElementById('postId');
const postTitle = document.getElementById('postTitle');
const postSlug = document.getElementById('postSlug');
const postSummary = document.getElementById('postSummary');
const postContent = document.getElementById('postContent');
const postStatus = document.getElementById('postStatus');
const savePostButton = document.getElementById('savePostButton');
const deletePostButton = document.getElementById('deletePostButton');
const viewPostLink = document.getElementById('viewPostLink');
const editorTitle = document.getElementById('editorTitle');
const editorSubtitle = document.getElementById('editorSubtitle');
const editorStatus = document.getElementById('editorStatus');
const formMessage = document.getElementById('formMessage');

let posts = [];
let activeId = '';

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
    button.textContent = 'Đang lưu...';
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
  if (response.status === 401) {
    location.assign('/login');
    throw new Error('Phiên đăng nhập đã hết hạn.');
  }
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

function statusLabel(status) {
  return status === 'published' ? 'Đã xuất bản' : 'Bản nháp';
}

function matchesFilters(post) {
  const status = postStatusFilter.value;
  if (status !== 'all' && post.status !== status) return false;
  const term = postSearch.value.trim().toLowerCase();
  if (!term) return true;
  return `${post.title} ${post.slug} ${post.author_display_name || ''}`
    .toLowerCase()
    .includes(term);
}

function setStatusPill(status) {
  if (!status) {
    editorStatus.hidden = true;
    return;
  }
  editorStatus.hidden = false;
  editorStatus.textContent = statusLabel(status);
  editorStatus.classList.toggle('is-published', status === 'published');
  editorStatus.classList.toggle('is-draft', status === 'draft');
}

function renderPosts() {
  const filtered = posts.filter(matchesFilters);
  postList.replaceChildren();
  postCount.textContent = `Hiển thị ${filtered.length} / ${posts.length} bài viết`;

  if (!filtered.length) {
    const empty = el('div', 'post-list-empty');
    empty.textContent = posts.length
      ? 'Không tìm thấy bài viết phù hợp.'
      : 'Chưa có bài viết nào. Bấm "Bài viết mới" để bắt đầu.';
    postList.append(empty);
    return;
  }

  for (const post of filtered) {
    const button = el('button', `post-item${post.id === activeId ? ' is-active' : ''}`);
    button.type = 'button';

    const title = el('span', 'post-item-title');
    title.textContent = post.title;

    const meta = el('span', 'post-item-meta');
    const status = el('span');
    status.textContent = statusLabel(post.status);
    const date = el('span');
    date.textContent = formatDate(post.published_at || post.updated_at);
    const author = el('span');
    author.textContent = post.author_display_name || post.author_username || '';
    meta.append(status, date, author);

    button.append(title, meta);
    button.addEventListener('click', () => selectPost(post.id));
    postList.append(button);
  }
}

function fillForm(post) {
  postId.value = post.id;
  postTitle.value = post.title;
  postSlug.value = post.slug;
  postSummary.value = post.summary || '';
  postContent.value = post.content || '';
  postStatus.value = post.status;
  editorTitle.textContent = 'Chỉnh sửa bài viết';
  editorSubtitle.textContent = `Cập nhật lần cuối ${formatDate(post.updated_at)}`;
  setStatusPill(post.status);
  deletePostButton.hidden = false;
  if (post.status === 'published') {
    viewPostLink.href = `/blog/${encodeURIComponent(post.slug)}`;
    viewPostLink.hidden = false;
  } else {
    viewPostLink.hidden = true;
  }
}

function newPost() {
  activeId = '';
  postForm.reset();
  postId.value = '';
  postStatus.value = 'draft';
  editorTitle.textContent = 'Bài viết mới';
  editorSubtitle.textContent = 'Lưu nháp trước, xuất bản khi đã sẵn sàng.';
  setStatusPill('');
  deletePostButton.hidden = true;
  viewPostLink.hidden = true;
  showMessage(formMessage, '');
  renderPosts();
  postTitle.focus();
}

async function selectPost(id) {
  try {
    const payload = await requestJson(`/api/blog/posts/${encodeURIComponent(id)}`);
    activeId = payload.post.id;
    fillForm(payload.post);
    showMessage(formMessage, '');
    renderPosts();
  } catch (error) {
    showMessage(listMessage, error.message, 'error');
  }
}

async function loadPosts() {
  try {
    const payload = await requestJson('/api/blog/posts');
    posts = Array.isArray(payload.posts) ? payload.posts : [];
    showMessage(listMessage, '');
    renderPosts();
  } catch (error) {
    showMessage(listMessage, error.message, 'error');
  }
}

async function loadCurrentAccount() {
  try {
    const payload = await requestJson('/api/auth/me');
    const account = payload.account;
    adminName.textContent = account.display_name || account.username;
    if (!['admin', 'editor'].includes(account.role)) {
      location.assign('/blog');
      return;
    }
    if (account.role === 'admin') accountsNavLink.hidden = false;
  } catch (error) {
    showMessage(listMessage, error.message, 'error');
  }
}

postForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  const id = postId.value;
  const payload = {
    title: postTitle.value,
    slug: postSlug.value,
    summary: postSummary.value,
    content: postContent.value,
    status: postStatus.value,
  };
  setBusy(savePostButton, true);
  showMessage(formMessage, '');
  try {
    const response = await requestJson(
      id ? `/api/blog/posts/${encodeURIComponent(id)}` : '/api/blog/posts',
      {
        method: id ? 'PUT' : 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      },
    );
    activeId = response.post.id;
    fillForm(response.post);
    await loadPosts();
    renderPosts();
    showMessage(formMessage, 'Đã lưu bài viết.', 'success');
  } catch (error) {
    showMessage(formMessage, error.message, 'error');
  } finally {
    setBusy(savePostButton, false);
  }
});

deletePostButton.addEventListener('click', async () => {
  const id = postId.value;
  if (!id) return;
  if (!window.confirm('Xóa bài viết này? Thao tác không thể hoàn tác.')) return;
  setBusy(deletePostButton, true);
  try {
    await requestJson(`/api/blog/posts/${encodeURIComponent(id)}`, { method: 'DELETE' });
    newPost();
    await loadPosts();
    showMessage(formMessage, 'Đã xóa bài viết.', 'success');
  } catch (error) {
    showMessage(formMessage, error.message, 'error');
  } finally {
    setBusy(deletePostButton, false);
  }
});

newPostButton.addEventListener('click', newPost);
postSearch.addEventListener('input', renderPosts);
postStatusFilter.addEventListener('change', renderPosts);

logoutButton.addEventListener('click', async () => {
  logoutButton.disabled = true;
  try {
    await fetch('/api/auth/logout', { method: 'POST' });
  } finally {
    location.assign('/login');
  }
});

loadCurrentAccount().then(loadPosts);
newPost();
