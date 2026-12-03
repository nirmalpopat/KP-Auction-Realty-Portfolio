// Browser E2E: #/admin must not boot the property catalog first (TC-ADM-010, J-04-02).
// E2E_BASE_URL=http://127.0.0.1:8001 CHROME_PATH=... node --test frontend/tests/e2e
const test = require('node:test');
const assert = require('node:assert/strict');
const {
  BASE_URL,
  e2eSkipReason,
  launchBrowser,
  trackCatalogApiRequests,
  readAdminBootUiState,
} = require('./_e2e_helpers');

const SKIP = e2eSkipReason();

async function waitForAdminWorkspace(page, timeout = 60000) {
  await page.waitForFunction(
    () => {
      const ws = document.getElementById('adminScreenDashboardWorkspace');
      return ws && !ws.classList.contains('hidden');
    },
    { timeout },
  );
}

async function loginViaAdminGate(page) {
  await page.waitForSelector('#adminScreenGateSubmitBtn', { visible: true, timeout: 30000 });
  await page.evaluate(async () => {
    const authModal = document.getElementById('authModal');
    if (authModal) authModal.classList.add('hidden');
    const mobile = document.getElementById('adminScreenMobileInput');
    if (mobile) mobile.value = '9999999999';
    const otp = document.getElementById('adminScreenOtpInput');
    if (otp) otp.value = 'Kp@11111';
    await handleAdminScreenGateSubmit({ preventDefault() {} });
  });
  await waitForAdminWorkspace(page, 60000);
}

test('guest #/admin shows admin gate without catalog property API boot', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const catalogApi = trackCatalogApiRequests(page);
    await page.goto(`${BASE_URL}/#/admin`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(
      () => {
        const admin = document.getElementById('adminPortalScreenSection');
        return admin && !admin.classList.contains('hidden');
      },
      { timeout: 30000 },
    );
    await new Promise(r => setTimeout(r, 500));

    const ui = await readAdminBootUiState(page);
    assert.equal(ui.hash, '#/admin');
    assert.equal(ui.adminHidden, false, 'admin screen should be visible');
    assert.equal(ui.catalogHidden, true, 'catalog must stay hidden on admin deep-link');
    assert.equal(ui.kpBootAdmin, true, 'kp-boot-admin class should be set');
    assert.equal(ui.gateHidden, false, 'guest should see admin login gate');

    assert.equal(
      catalogApi.urls.length,
      0,
      `catalog API must not run on #/admin boot; got: ${catalogApi.urls.join(', ')}`,
    );
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});

test('admin logs in on #/admin gate without catalog property API boot', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const catalogApi = trackCatalogApiRequests(page);
    await page.goto(`${BASE_URL}/#/admin`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(
      () => {
        const admin = document.getElementById('adminPortalScreenSection');
        return admin && !admin.classList.contains('hidden');
      },
      { timeout: 30000 },
    );

    const bootCatalogCalls = catalogApi.urls.length;
    assert.equal(bootCatalogCalls, 0, `catalog API on #/admin boot: ${catalogApi.urls.join(', ')}`);

    await loginViaAdminGate(page);
    await new Promise(r => setTimeout(r, 500));

    const ui = await readAdminBootUiState(page);
    assert.equal(ui.catalogHidden, true);
    assert.equal(ui.workspaceHidden, false, 'admin dashboard workspace should be visible after gate login');
    assert.equal(catalogApi.urls.length, bootCatalogCalls, `login must not trigger catalog boot: ${catalogApi.urls.join(', ')}`);
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});

test('navigating hash to #/admin after catalog load hides catalog without duplicate property fetch storm', {
  skip: SKIP,
  timeout: 180000,
}, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.goto(`${BASE_URL}/`, { waitUntil: 'domcontentloaded', timeout: 90000 });
    await page.waitForResponse(
      r => /\/api\/v1\/properties\b/.test(r.url()) && r.status() === 200,
      { timeout: 120000 },
    );

    const catalogApi = trackCatalogApiRequests(page);
    await page.evaluate(() => {
      window.location.hash = '#/admin';
    });
    await page.waitForFunction(
      () => {
        const admin = document.getElementById('adminPortalScreenSection');
        return admin && !admin.classList.contains('hidden');
      },
      { timeout: 30000 },
    );
    await new Promise(r => setTimeout(r, 400));

    const ui = await readAdminBootUiState(page);
    assert.equal(ui.hash, '#/admin');
    assert.equal(ui.catalogHidden, true);
    assert.equal(catalogApi.urls.length, 0, `hash change should not re-fetch catalog: ${catalogApi.urls.join(', ')}`);
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});
