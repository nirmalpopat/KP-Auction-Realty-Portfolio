const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');
const html = fs.readFileSync(INDEX_HTML, 'utf8');

test('index.html contains #loginBenefitsModal markup with 5 key investor benefits including KP Recommended', () => {
  assert.ok(html.includes('id="loginBenefitsModal"'), 'loginBenefitsModal must exist in DOM');
  assert.match(html, /Why Sign In to[\s\S]*?KP Auction Realty/);
  assert.match(html, /Unlock Advance Mode/);
  assert.match(html, /KP Recommended Hot Deals/);
  assert.match(html, /Save &amp; Track Favorites Anytime/);
  assert.match(html, /Compare Properties Side-by-Side/);
  assert.match(html, /Official Bank Notices &amp; Tender PDFs/);
  assert.ok(html.includes('id="loginBenefitsCtaBtn"'), 'Call to action button must exist');
  assert.ok(html.includes('id="loginBenefitsDismissBtn"'), 'Dismiss button must exist');
});

test('openLoginBenefitsModal reveals the modal and closeLoginBenefitsModal hides and persists', () => {
  let modalClasses = ['hidden'];
  const storage = {};
  const sessionStorage = {};

  const mockModal = {
    classList: {
      contains: (c) => modalClasses.includes(c),
      add: (c) => { if (!modalClasses.includes(c)) modalClasses.push(c); },
      remove: (c) => { modalClasses = modalClasses.filter(x => x !== c); },
    },
  };

  const sandbox = loadPageFunctions(
    ['openLoginBenefitsModal', 'closeLoginBenefitsModal'],
    {
      window: {},
      document: {
        getElementById: (id) => (id === 'loginBenefitsModal' ? mockModal : null),
      },
      localStorage: {
        setItem: (k, v) => { storage[k] = v; },
        getItem: (k) => storage[k] || null,
      },
      sessionStorage: {
        setItem: (k, v) => { sessionStorage[k] = v; },
        getItem: (k) => sessionStorage[k] || null,
      },
    }
  );

  // 1. Open modal
  sandbox.openLoginBenefitsModal();
  assert.equal(modalClasses.includes('hidden'), false);
  assert.equal(modalClasses.includes('flex'), true);

  // 2. Close modal with persistence
  sandbox.closeLoginBenefitsModal(true);
  assert.equal(modalClasses.includes('hidden'), true);
  assert.equal(modalClasses.includes('flex'), false);
  assert.equal(storage['kp_login_benefits_seen'], 'true');
  assert.equal(sessionStorage['kp_login_benefits_dismissed'], 'true');
});

test('openLoginBenefitsAuth closes benefits modal and launches authModal', () => {
  let benefitsClosed = false;
  let authOpenedTab = '';

  const sandbox = loadPageFunctions(
    ['openLoginBenefitsAuth'],
    {
      closeLoginBenefitsModal: () => { benefitsClosed = true; },
      openAuthModal: (tab) => { authOpenedTab = tab; },
    }
  );

  sandbox.openLoginBenefitsAuth('login');
  assert.equal(benefitsClosed, true, 'Must close benefits popup before opening auth modal');
  assert.equal(authOpenedTab, 'login', 'Must pass correct auth tab');
});

test('Advance mode is gated to authenticated users only', () => {
  let toastMsg = '';
  let benefitsOpened = false;

  const mockWindow = {
    currentAuthUser: null,
  };

  const sandbox = loadPageFunctions(
    ['setExperienceMode'],
    {
      window: mockWindow,
      showToast: (msg) => { toastMsg = msg; },
      openLoginBenefitsModal: () => { benefitsOpened = true; },
      updateModeSwitcherUI: () => {},
      localStorage: {
        setItem: () => {},
        getItem: () => 'basic',
      },
    }
  );

  // 1. Attempt to set advance mode without login
  sandbox.setExperienceMode('advance');
  assert.match(toastMsg, /Advance Mode is exclusively for logged-in investors/);
  assert.equal(benefitsOpened, true, 'Must trigger login benefits modal');

  // 2. Set advance mode with valid logged in user
  mockWindow.currentAuthUser = { id: 1, email: 'investor@test.com' };
  toastMsg = '';
  benefitsOpened = false;
  sandbox.setExperienceMode('advance');
  assert.equal(toastMsg, '', 'Must not show restriction toast when logged in');
  assert.equal(benefitsOpened, false, 'Must not open benefits modal when logged in');
});

test('KP Recommended filter group is gated to authenticated users only', () => {
  let toastMsg = '';
  let benefitsOpened = false;
  let filtersApplied = false;

  const mockWindow = {
    currentAuthUser: null,
  };
  const mockFilterState = {
    recommendedGroupOnly: false,
  };

  const sandbox = loadPageFunctions(
    ['toggleRecommendedFilterGroup'],
    {
      window: mockWindow,
      filterState: mockFilterState,
      showToast: (msg) => { toastMsg = msg; },
      openLoginBenefitsModal: () => { benefitsOpened = true; },
      syncRecommendedGroupUI: () => {},
      applyFiltersAndSort: () => { filtersApplied = true; },
    }
  );

  // 1. Attempt to toggle KP Recommended without login
  sandbox.toggleRecommendedFilterGroup();
  assert.match(toastMsg, /KP Recommended deals are exclusively for logged-in investors/);
  assert.equal(benefitsOpened, true, 'Must trigger login benefits modal');
  assert.equal(mockFilterState.recommendedGroupOnly, false, 'Filter must remain inactive');
  assert.equal(filtersApplied, false, 'Must not apply filters when blocked');

  // 2. Toggle KP Recommended with valid logged in user
  mockWindow.currentAuthUser = { id: 1, email: 'investor@test.com' };
  toastMsg = '';
  benefitsOpened = false;
  sandbox.toggleRecommendedFilterGroup();
  assert.equal(toastMsg, '', 'Must not show restriction toast when logged in');
  assert.equal(benefitsOpened, false, 'Must not open benefits modal when logged in');
  assert.equal(mockFilterState.recommendedGroupOnly, true, 'Filter must be activated');
  assert.equal(filtersApplied, true, 'Must trigger applyFiltersAndSort');
});
