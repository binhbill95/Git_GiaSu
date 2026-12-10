// ThirtyTutors - global top-bar profile menu (index.html - present on every
// page). Owns `currentProfile` identity for pages that don't load the
// learning page's fuller state.js/profiles.js bootstrap, and the
// profile-menu button + its dropdown (Settings, Switch profile).
//
// currentProfile/conversationsCache/currentConversationId used to be
// declared in state.js (learning-page only). They're declared here now,
// since the profile-menu button and the Settings modal (settings.js,
// also now global) both need currentProfile on every page, not just the
// learning page. conversationsCache/currentConversationId stay at their
// empty defaults everywhere except the learning page, where
// conversations.js populates them exactly as before - see settings.js's
// own header comment for what that means for its Learning/Data-controls
// panes on other pages.
//
// The learning page's init.js/profiles.js still do their own, richer
// profile bootstrap (loading the conversation list, connecting the
// websocket, etc.) via applyProfile() in profiles.js - this file's
// initProfileMenu() below is a lighter, independent fetch that runs
// there too, but the two don't conflict: both just assign the same
// shared `currentProfile` variable, and whichever finishes last wins,
// which is harmless since they fetch the identical record.

let currentProfile = null;
let conversationsCache = [];
let currentConversationId = null;
var currentAccount = null;

async function fetchProfile(id) {
  const res = await fetch(`/api/profiles/${id}`);
  if (!res.ok) throw new Error('Profile not found');
  return res.json();
}

const profileMenuBtn = document.getElementById('profileMenuBtn');
const profileMenuDropdown = document.getElementById('profileMenuDropdown');
const profileMenuSettingsBtn = document.getElementById('profileMenuSettingsBtn');
const profileMenuSwitchBtn = document.getElementById('profileMenuSwitchBtn');
const profileMenuLogoutBtn = document.getElementById('profileMenuLogoutBtn');
const adminAccountsLink = document.getElementById('adminAccountsLink');
const blogManageLink = document.getElementById('blogManageLink');
const publicLoginLink = document.getElementById('publicLoginLink');
const isPublicPage = document.body.classList.contains('public-page')
  || document.body.classList.contains('marketing-page');

function refreshProfileMenuButton() {
  if (currentProfile) {
    profileMenuBtn.textContent = (currentProfile.name[0] || '?').toUpperCase();
    profileMenuBtn.title = currentAccount ? `${currentAccount.display_name} · ${currentProfile.name}` : currentProfile.name;
    profileMenuBtn.classList.remove('profile-menu-btn-login');
  } else {
    profileMenuBtn.textContent = currentAccount ? (currentAccount.display_name[0] || '?').toUpperCase() : '...';
    profileMenuBtn.title = currentAccount ? currentAccount.display_name : 'Account';
    profileMenuBtn.classList.remove('profile-menu-btn-login');
  }
}

function closeProfileMenuDropdown() {
  profileMenuDropdown.classList.remove('visible');
}

profileMenuBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  if (!currentProfile) {
    if (!currentAccount) return;
  }
  profileMenuDropdown.classList.toggle('visible');
  // Forces an immediate repaint - see profileDetail.js's openProfileDetail
  // for the full explanation of this same display:none/block toggle glitch.
  void profileMenuDropdown.offsetHeight;
});
document.addEventListener('click', (e) => {
  if (!profileMenuDropdown.contains(e.target) && e.target !== profileMenuBtn) closeProfileMenuDropdown();
});

profileMenuSettingsBtn.addEventListener('click', () => {
  closeProfileMenuDropdown();
  if (typeof openSettingsModal === 'function') openSettingsModal();
});

profileMenuSwitchBtn.addEventListener('click', () => {
  closeProfileMenuDropdown();
  window.location.href = '/profiles';
});

profileMenuLogoutBtn.addEventListener('click', async () => {
  closeProfileMenuDropdown();
  await fetch('/api/auth/logout', { method: 'POST' });
  localStorage.removeItem('tutorProfileId');
  window.location.href = '/login';
});

async function initProfileMenu() {
  try {
    const response = await fetch('/api/auth/me');
    if (!response.ok) throw new Error('Authentication required');
    const identity = await response.json();
    currentAccount = identity.account;
    publicLoginLink.hidden = true;
    adminAccountsLink.hidden = currentAccount.role !== 'admin';
    blogManageLink.hidden = !['admin', 'editor'].includes(currentAccount.role);
    if (currentAccount.role !== 'admin') {
      document.getElementById('updateBellWrap').hidden = true;
      document.querySelector('.settings-cat-btn[data-cat="updates"]').hidden = true;
      document.getElementById('settingsOpenDataFolderBtn').hidden = true;
      document.getElementById('settingsImportProfileBtn').hidden = true;
      document.getElementById('settingsImportProfileFile').hidden = true;
      document.getElementById('settingsOpenBackupsFolderBtn').hidden = true;
      document.querySelector('.danger-zone').hidden = true;
    }
    const savedId = localStorage.getItem('tutorProfileId');
    const selected = identity.profiles.find((profile) => profile.id === savedId) || identity.profiles[0];
    if (!selected) {
      currentProfile = null;
      if (!isPublicPage && window.location.pathname !== '/admin/accounts') {
        window.location.href = currentAccount.role === 'admin' ? '/admin/accounts' : '/landing';
        return;
      }
      refreshProfileMenuButton();
      return;
    }
    currentProfile = await fetchProfile(selected.id);
    localStorage.setItem('tutorProfileId', selected.id);
  } catch (e) {
    currentProfile = null;
    if (isPublicPage) {
      document.getElementById('profileMenuWrap').hidden = true;
      document.getElementById('profileSwitcherLink').hidden = true;
      document.getElementById('updateBellWrap').hidden = true;
      publicLoginLink.hidden = false;
      return;
    }
    localStorage.removeItem('tutorProfileId');
    window.location.href = '/login';
    return;
  }
  refreshProfileMenuButton();
}
initProfileMenu();
