const supportMessage = document.getElementById('supportMessage');
const supportContacts = document.getElementById('supportContacts');
const supportEmptyMessage = document.getElementById('supportEmptyMessage');
const supportLoadStatus = document.getElementById('supportLoadStatus');
const supportAdminPanel = document.getElementById('supportAdminPanel');
const supportAdminForm = document.getElementById('supportAdminForm');
const supportSaveButton = document.getElementById('supportSaveButton');
const supportSaveStatus = document.getElementById('supportSaveStatus');

const supportInputs = {
  message: document.getElementById('supportMessageInput'),
  zalo_url: document.getElementById('supportZaloInput'),
  email: document.getElementById('supportEmailInput'),
  phone: document.getElementById('supportPhoneInput'),
  hours: document.getElementById('supportHoursInput'),
};

function appendSupportLink(label, value, href, icon) {
  if (!value) return;
  const link = document.createElement('a');
  link.className = 'support-contact';
  link.href = href;
  link.rel = 'noopener noreferrer';
  if (href.startsWith('http:') || href.startsWith('https:')) link.target = '_blank';

  const iconElement = document.createElement('span');
  iconElement.className = 'support-contact-icon';
  iconElement.setAttribute('aria-hidden', 'true');
  iconElement.textContent = icon;

  const text = document.createElement('span');
  text.className = 'support-contact-text';
  const title = document.createElement('strong');
  title.textContent = label;
  const detail = document.createElement('span');
  detail.textContent = value;
  text.append(title, detail);
  link.append(iconElement, text);
  supportContacts.appendChild(link);
}

function renderSupportInfo(info) {
  supportMessage.textContent = info.message;
  supportMessage.hidden = !info.message;
  supportContacts.replaceChildren();

  appendSupportLink('Chat on Zalo', info.zalo_url, info.zalo_url, 'Z');
  appendSupportLink('Email us', info.email, `mailto:${info.email}`, '✉');
  appendSupportLink('Call us', info.phone, `tel:${info.phone.replace(/[^\d+]/g, '')}`, '☎');

  if (info.hours) {
    const hours = document.createElement('p');
    hours.className = 'support-hours';
    hours.textContent = `Support hours: ${info.hours}`;
    supportContacts.appendChild(hours);
  }
  supportEmptyMessage.hidden = supportContacts.childElementCount > 0;
}

function populateSupportForm(info) {
  Object.entries(supportInputs).forEach(([key, input]) => {
    input.value = info[key] || '';
  });
}

async function loadSupportInfo() {
  supportLoadStatus.textContent = 'Loading support contacts...';
  try {
    const response = await fetch('/api/support');
    if (!response.ok) throw new Error(`Request failed (${response.status}).`);
    const data = await response.json();
    renderSupportInfo(data.support);
    if (data.can_edit) {
      populateSupportForm(data.support);
      supportAdminPanel.hidden = false;
    }
    supportLoadStatus.textContent = '';
  } catch (error) {
    supportLoadStatus.textContent = `Could not load support contacts: ${error.message}`;
  }
}

supportAdminForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  supportSaveButton.disabled = true;
  supportSaveStatus.textContent = 'Saving...';
  const payload = Object.fromEntries(
    Object.entries(supportInputs).map(([key, input]) => [key, input.value.trim()]),
  );
  try {
    const response = await fetch('/api/support', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Request failed (${response.status}).`);
    renderSupportInfo(data.support);
    supportSaveStatus.textContent = 'Contact details saved.';
  } catch (error) {
    supportSaveStatus.textContent = `Could not save contact details: ${error.message}`;
  } finally {
    supportSaveButton.disabled = false;
  }
});

loadSupportInfo();
