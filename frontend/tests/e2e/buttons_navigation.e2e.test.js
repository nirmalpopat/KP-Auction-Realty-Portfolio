// Full Browser Automation Test Suite: Button Interactions, In-Page Navigation, PDP, and Deep-Links
// Run with: node --test repo/frontend/tests/e2e/buttons_navigation.e2e.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const {
  BASE_URL,
  e2eSkipReason,
  launchBrowser,
  safeCloseBrowser,
  trackCatalogApiRequests,
} = require('./_e2e_helpers');

const SKIP = e2eSkipReason();

test('E2E: Homepage catalog, verified live badge, and card grid render correctly', { skip: SKIP, timeout: 60000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2', timeout: 30000 });

    // 1. Verify Top Header Badge displays verified live count (e.g. 436 Verified Live / 477 Verified Live)
    const badgeText = await page.$eval('#navLiveBadgeText', el => el.textContent.trim());
    assert.match(badgeText, /\d+\s+(Verified\s+Live|Live)/, 'Header badge must display live properties count');

    // 2. Verify Property cards rendered
    const cardCount = await page.$$eval('.prop-card', cards => cards.length);
    assert.ok(cardCount > 0, `Expected property cards to render, found: ${cardCount}`);

    // 3. Verify Human verification slider is NOT blocking the screen
    const modalDisplay = await page.$eval('#kpBotVerificationModal', el => getComputedStyle(el).display);
    assert.equal(modalDisplay, 'none', 'Bot verification modal must remain hidden');
  } finally {
    await safeCloseBrowser(browser);
  }
});

test('E2E: Property Detail Page (PDP) open, in-page tab buttons, and Back button work smoothly', { skip: SKIP, timeout: 90000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.evaluateOnNewDocument(() => {
      localStorage.setItem('kp_login_benefits_seen', 'true');
      sessionStorage.setItem('kp_login_benefits_dismissed', 'true');
    });
    await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2', timeout: 30000 });

    // Click the first property card to open PDP
    await page.waitForSelector('.prop-card', { timeout: 15000 });
    await page.evaluate(() => {
      const bModal = document.getElementById('loginBenefitsModal');
      if (bModal) bModal.classList.add('hidden');
      const card = document.querySelector('.prop-card');
      if (card) card.click();
    });

    // Wait for PDP to open
    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      return pdp && !pdp.classList.contains('hidden');
    }, { timeout: 15000 });

    const pdpTitle = await page.$eval('#pdpHeaderTitle', el => el.textContent.trim());
    assert.ok(pdpTitle && pdpTitle !== 'Property Title Loading...', 'PDP header title must be populated');

    // Test in-page navigation: Photos & 360° button
    const photosBtn = await page.$('button[onclick*="pdpSecPhotos"]');
    assert.ok(photosBtn, 'Photos & 360° in-page navigation button must exist');
    await photosBtn.click();
    await page.waitForTimeout ? await page.waitForTimeout(400) : await new Promise(r => setTimeout(r, 400));

    // Ensure hash did not cause catalog redirect
    const hashAfterPhotos = await page.evaluate(() => window.location.hash);
    assert.ok(!hashAfterPhotos.includes('#catalog') && hashAfterPhotos.includes('property/'), 'In-page button must not break property hash');
    const isPdpStillOpen1 = await page.evaluate(() => !document.getElementById('propertyDetailViewSection').classList.contains('hidden'));
    assert.equal(isPdpStillOpen1, true, 'PDP must remain open after clicking Photos & 360°');

    // Test in-page navigation: Auction Schedule button
    const schedBtn = await page.$('button[onclick*="pdpSecSchedule"]');
    assert.ok(schedBtn, 'Auction Schedule in-page navigation button must exist');
    await schedBtn.click();
    await new Promise(r => setTimeout(r, 400));

    const isPdpStillOpen2 = await page.evaluate(() => !document.getElementById('propertyDetailViewSection').classList.contains('hidden'));
    assert.equal(isPdpStillOpen2, true, 'PDP must remain open after clicking Auction Schedule');

    // Test "← Back to Properties" button
    await page.evaluate(() => {
      const btn = document.getElementById('pdpBreadcrumbBackBtn');
      if (btn) btn.click();
    });
    await new Promise(r => setTimeout(r, 400));

    // Verify catalog view is restored and PDP is closed
    const catalogVisible = await page.evaluate(() => !document.getElementById('catalogViewSection').classList.contains('hidden'));
    const pdpHidden = await page.evaluate(() => document.getElementById('propertyDetailViewSection').classList.contains('hidden'));
    assert.equal(catalogVisible, true, 'Catalog section must be visible after clicking Back');
    assert.equal(pdpHidden, true, 'PDP section must be hidden after clicking Back');
  } finally {
    await safeCloseBrowser(browser);
  }
});

test('E2E: Direct property deep-link loads instantly WITHOUT redundant ?page=1&limit=12 API call', { skip: SKIP, timeout: 60000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const reqTracker = trackCatalogApiRequests(page);

    // Navigate directly to property 5956603
    await page.goto(`${BASE_URL}/#/property/5956603`, { waitUntil: 'networkidle2', timeout: 30000 });

    // Verify PDP opened directly
    const pdpTitle = await page.$eval('#pdpHeaderTitle', el => el.textContent.trim());
    assert.ok(pdpTitle.includes('Shree Balaji Laxmi Aagral'), `PDP title loaded: ${pdpTitle}`);

    // Verify no redundant ?page=1&limit=12 or ?page=1 calls were made
    const paginationCalls = reqTracker.urls.filter(u => u.includes('limit=12') || u.includes('page=1'));
    assert.equal(
      paginationCalls.length,
      0,
      `Direct deep-link must NOT call catalog pagination API on boot, found calls: ${JSON.stringify(paginationCalls)}`,
    );

    // Verify human verification veil is not blocking
    const modalDisplay = await page.$eval('#kpBotVerificationModal', el => getComputedStyle(el).display);
    assert.equal(modalDisplay, 'none', 'Bot verification modal must remain hidden on direct link');

    reqTracker.detach();
  } finally {
    await safeCloseBrowser(browser);
  }
});

test('E2E: Login benefits onboarding popup appears for first-time unauthenticated visitors and opens auth modal', { skip: SKIP, timeout: 60000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    // Fresh session with no localStorage / sessionStorage
    await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2', timeout: 30000 });

    // Wait for the gentle onboarding popup to appear (triggered after ~1.6s)
    await page.waitForFunction(() => {
      const modal = document.getElementById('loginBenefitsModal');
      return modal && !modal.classList.contains('hidden') && modal.classList.contains('flex');
    }, { timeout: 15000 });

    const modalTitle = await page.$eval('#loginBenefitsModal h3', el => el.textContent.trim());
    assert.match(modalTitle, /Why Sign In to[\s\S]*?KP Auction Realty/);

    // Click "Log In / Sign Up Free (Instant Access)" CTA button
    const ctaBtn = await page.$('#loginBenefitsCtaBtn');
    assert.ok(ctaBtn, 'Benefits CTA button must exist');
    await ctaBtn.click();
    await new Promise(r => setTimeout(r, 400));

    // Verify benefits popup is closed and auth modal opened
    const benefitsHidden = await page.evaluate(() => document.getElementById('loginBenefitsModal').classList.contains('hidden'));
    const authModalOpen = await page.evaluate(() => !document.getElementById('authModal').classList.contains('hidden'));
    assert.equal(benefitsHidden, true, 'Benefits modal must close when clicking CTA');
    assert.equal(authModalOpen, true, 'Auth modal must open when clicking Benefits CTA');
  } finally {
    await safeCloseBrowser(browser);
  }
});

test('E2E: Advance mode is gated: switching to Advance while logged out prompts login benefits modal', { skip: SKIP, timeout: 60000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    // Dismiss first-time onboarding popup so we can test explicit user toggle
    await page.evaluateOnNewDocument(() => {
      localStorage.setItem('kp_login_benefits_seen', 'true');
    });
    await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2', timeout: 30000 });

    // Ensure user is logged out and in basic mode
    const initialMode = await page.evaluate(() => window.appExperienceMode);
    assert.equal(initialMode, 'basic', 'Initial unauthenticated mode must be basic');

    // Click Top Header "Advance" button
    const advanceBtn = await page.$('#navModeAdvanceBtn');
    assert.ok(advanceBtn, 'Top navbar Advance mode button must exist');
    await advanceBtn.click();
    await new Promise(r => setTimeout(r, 400));

    // Mode must remain basic
    const modeAfterClick = await page.evaluate(() => window.appExperienceMode);
    assert.equal(modeAfterClick, 'basic', 'Mode must remain basic when unauthenticated');

    // Login benefits modal must be opened to explain the advantage
    const benefitsVisible = await page.evaluate(() => {
      const m = document.getElementById('loginBenefitsModal');
      return m && !m.classList.contains('hidden');
    });
    assert.equal(benefitsVisible, true, 'Login benefits modal must open to inform user of advance mode advantages');
  } finally {
    await safeCloseBrowser(browser);
  }
});

test('E2E: KP Recommended filter is gated: clicking when logged out prompts login benefits modal', { skip: SKIP, timeout: 60000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    // Dismiss first-time auto-onboarding popup
    await page.evaluateOnNewDocument(() => {
      localStorage.setItem('kp_login_benefits_seen', 'true');
    });
    await page.goto(`${BASE_URL}/`, { waitUntil: 'networkidle2', timeout: 30000 });

    // Verify initial filter state is false
    const initRecState = await page.evaluate(() => window.filterState ? window.filterState.recommendedGroupOnly : false);
    assert.equal(initRecState, false, 'KP Recommended filter must be initially inactive');

    // Click "KP Recommended" toolbar button
    const recBtn = await page.$('#toolbarRecommendedBtn');
    assert.ok(recBtn, 'Toolbar KP Recommended button must exist');
    await recBtn.click();
    await new Promise(r => setTimeout(r, 400));

    // Filter must remain inactive
    const recStateAfterClick = await page.evaluate(() => window.filterState ? window.filterState.recommendedGroupOnly : false);
    assert.equal(recStateAfterClick, false, 'KP Recommended filter must remain inactive when logged out');

    // Login benefits modal must be displayed
    const benefitsVisible = await page.evaluate(() => {
      const m = document.getElementById('loginBenefitsModal');
      return m && !m.classList.contains('hidden');
    });
    assert.equal(benefitsVisible, true, 'Login benefits modal must open to explain KP Recommended advantages');
  } finally {
    await safeCloseBrowser(browser);
  }
});

