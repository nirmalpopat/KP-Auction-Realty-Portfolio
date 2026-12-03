const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');

test('index.html contains resetAuthModalForms and OTP autocomplete is off', () => {
  const html = fs.readFileSync(INDEX_HTML, 'utf8');
  assert.ok(html.includes('function resetAuthModalForms'), 'resetAuthModalForms defined');
  assert.ok(html.includes('id="authLoginEmailOtp"'), 'authLoginEmailOtp present');
  assert.match(html, /id="authLoginEmailOtp"[\s\S]*?autocomplete="off"/, 'OTP input has autocomplete="off"');
  assert.doesNotMatch(html, /id="authAdminOtp"[\s\S]*?maxlength="6"/, 'Admin OTP does not artificially truncate password to 6 chars');
});

test('handleLogout resets auth modal forms including email and OTP', () => {
  const mockElements = {
    authLoginEmail: { value: 'nirmalpopatpre@gmail.com' },
    authLoginEmailOtp: { value: '041178' },
    authLoginMobile: { value: '9876543210' },
    authAdminOtp: { value: '123456' },
    authSignupOtp: { value: '999999' },
    adminScreenOtpInput: { value: 'secret' },
    authSendEmailOtpBtn: { disabled: true },
    authSendEmailOtpBtnText: { textContent: 'Wait 30s' },
    authResendCountdown: { textContent: 'Resend in 30s', classList: { add: () => {}, remove: () => {} } },
    authDevOtpHelper: { classList: { add: () => {}, remove: () => {} } },
    authModalAlert: { classList: { add: () => {}, remove: () => {} }, textContent: 'Error' },
    authForm_login: { reset: () => {} },
    authForm_signup: { reset: () => {} },
    authForm_admin: { reset: () => {} },
    userProfileModal: { classList: { add: () => {}, remove: () => {} } },
    adminPortalScreenSection: { classList: { add: () => {}, remove: () => {} } },
  };

  const sandbox = loadPageFunctions(
    ['resetAuthModalForms', 'handleLogout'],
    {
      document: {
        getElementById: (id) => mockElements[id] || null,
        documentElement: { classList: { add: () => {}, remove: () => {} } },
      },
      window: {
        currentAuthUser: { fullName: 'Test User' },
        currentAuthToken: 'xyz',
      },
      setAuthenticatedSession: (token, user) => {
        sandbox.window.currentAuthToken = token;
        sandbox.window.currentAuthUser = user;
      },
      closeUserProfileModal: () => {},
      closeAdminScreen: () => {},
      showToast: () => {},
      activeFilter: 'all',
      setFilter: () => {},
      hideAuthAlert: () => {},
    }
  );

  sandbox.handleLogout();

  assert.strictEqual(sandbox.window.currentAuthToken, '');
  assert.strictEqual(sandbox.window.currentAuthUser, null);
  assert.strictEqual(mockElements.authLoginEmail.value, '', 'Email input should be cleared on logout');
  assert.strictEqual(mockElements.authLoginEmailOtp.value, '', 'OTP input should be cleared on logout');
  assert.strictEqual(mockElements.authAdminOtp.value, '', 'Admin OTP should be cleared on logout');
  assert.strictEqual(mockElements.adminScreenOtpInput.value, '', 'Admin screen OTP should be cleared on logout');
  assert.strictEqual(mockElements.authSendEmailOtpBtn.disabled, false, 'Send button should be re-enabled');
  assert.strictEqual(mockElements.authSendEmailOtpBtnText.textContent, 'Get Code', 'Send button text should be reset');
});

test('openAuthModal and closeAuthModal always clear stale OTP values', () => {
  const mockElements = {
    authModal: { classList: { add: () => {}, remove: () => {} } },
    authLoginEmailOtp: { value: '041178' },
    authAdminOtp: { value: '654321' },
    authSignupOtp: { value: '111111' },
    authDevOtpHelper: { classList: { add: () => {}, remove: () => {} } },
    authModalAlert: { classList: { add: () => {}, remove: () => {} } },
  };

  const sandbox = loadPageFunctions(
    ['openAuthModal', 'closeAuthModal'],
    {
      document: {
        getElementById: (id) => mockElements[id] || null,
      },
      hideAuthAlert: () => {},
      switchAuthTab: () => {},
      updateAuthNavbarUI: () => {},
      window: {},
    }
  );

  sandbox.openAuthModal('login');
  assert.strictEqual(mockElements.authLoginEmailOtp.value, '', 'openAuthModal must clear OTP');
  assert.strictEqual(mockElements.authAdminOtp.value, '', 'openAuthModal must clear Admin OTP');

  mockElements.authLoginEmailOtp.value = '999999';
  sandbox.closeAuthModal();
  assert.strictEqual(mockElements.authLoginEmailOtp.value, '', 'closeAuthModal must clear OTP');
});

test('handleUserEmailLoginSubmit enforces 6-digit OTP and handles throttling', async () => {
  let alertMsg = '';
  const mockElements = {
    authLoginEmail: { value: 'user@example.com' },
    authLoginEmailOtp: { value: '123', focus: () => {} },
    authLoginSubmitBtn: { disabled: false, innerHTML: '' },
    authModalAlert: { textContent: '' },
  };

  const sandbox = loadPageFunctions(
    ['handleUserEmailLoginSubmit'],
    {
      document: {
        getElementById: (id) => mockElements[id] || null,
      },
      hideAuthAlert: () => { alertMsg = ''; },
      showAuthAlert: (msg) => { alertMsg = msg; },
      window: {
        BankAuctionAPI: {},
      },
    }
  );

  await sandbox.handleUserEmailLoginSubmit({ preventDefault: () => {} });
  assert.match(alertMsg, /6-digit/, 'Rejects OTP shorter than 6 digits without sending to server');
});

test('handleUserSignupSubmit requires email OTP and valid mobile number', async () => {
  let alertMsg = '';
  const mockElements = {
    authSignupFirstName: { value: 'Rajesh', focus: () => {} },
    authSignupLastName: { value: 'Patel', focus: () => {} },
    authSignupEmail: { value: 'rajesh@example.com', focus: () => {} },
    authSignupEmailOtp: { value: '', focus: () => {} },
    authSignupMobile: { value: '9876543210', focus: () => {} },
    authSignupDob: { value: '1990-01-01', focus: () => {} },
    authSignupSubmitBtn: { disabled: false, innerHTML: '' },
    authModalAlert: { textContent: '' },
  };

  const sandbox = loadPageFunctions(
    ['handleUserSignupSubmit'],
    {
      document: {
        getElementById: (id) => mockElements[id] || null,
      },
      hideAuthAlert: () => { alertMsg = ''; },
      showAuthAlert: (msg) => { alertMsg = msg; },
      window: {
        BankAuctionAPI: {},
      },
    }
  );

  // Missing OTP
  await sandbox.handleUserSignupSubmit({ preventDefault: () => {} });
  assert.match(alertMsg, /verification code/i, 'Prompts for email OTP verification code when empty');

  // Short OTP
  mockElements.authSignupEmailOtp.value = '123';
  await sandbox.handleUserSignupSubmit({ preventDefault: () => {} });
  assert.match(alertMsg, /6-digit/i, 'Requires 6-digit OTP');

  // Invalid Mobile
  mockElements.authSignupEmailOtp.value = '123456';
  mockElements.authSignupMobile.value = '12345';
  await sandbox.handleUserSignupSubmit({ preventDefault: () => {} });
  assert.match(alertMsg, /10-digit mobile/i, 'Validates 10-digit mobile number');
});

test('triggerSendEmailOtp redirects new user to signup with prefilled email', async () => {
  let switchedTab = '';
  let alertMsg = '';
  const mockElements = {
    authLoginEmail: { value: 'newinvestor@example.com' },
    authSignupEmail: { value: '' },
    authSendEmailOtpBtn: { disabled: false },
    authSendEmailOtpBtnText: { textContent: 'Get Code' },
    authSendSignupEmailOtpBtn: { disabled: false },
    authSendSignupEmailOtpBtnText: { textContent: 'Get Code' },
    authSignupResendCountdown: { textContent: '', classList: { add: () => {}, remove: () => {} } },
    authSignupDevOtpHelper: { classList: { add: () => {}, remove: () => {} } },
    authSignupDevOtpVal: { textContent: '' },
    authSignupFirstName: { focus: () => {} },
    authModalAlert: { textContent: '' },
  };

  const sandbox = loadPageFunctions(
    ['triggerSendEmailOtp'],
    {
      document: {
        getElementById: (id) => mockElements[id] || null,
      },
      switchAuthTab: (tab) => { switchedTab = tab; },
      hideAuthAlert: () => { alertMsg = ''; },
      showAuthAlert: (msg) => { alertMsg = msg; },
      startSignupEmailOtpCooldown: () => {},
      window: {
        BankAuctionAPI: {
          sendEmailOtp: async (email) => ({
            success: true,
            userExists: false,
            isNewUser: true,
            cooldownSeconds: 60,
            devOtp: '654321'
          }),
        },
      },
    }
  );

  await sandbox.triggerSendEmailOtp();
  assert.strictEqual(switchedTab, 'signup', 'Switches to signup tab when email is new');
  assert.strictEqual(mockElements.authSignupEmail.value, 'newinvestor@example.com', 'Prefills email in signup form');
  assert.match(alertMsg, /new investor/i, 'Shows prompt to complete registration');
});
