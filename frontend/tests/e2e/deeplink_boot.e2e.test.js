// Browser E2E: SPA deep-link boot must never flash the homepage catalog.
// Covers #/admin, #admin, /admin-portal, #/property/:id, missing id, hash leave.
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

async function readBootUi(page) {
  return page.evaluate(() => {
    const catalog = document.getElementById('catalogViewSection');
    const pdp = document.getElementById('propertyDetailViewSection');
    const admin = document.getElementById('adminPortalScreenSection');
    const cards = document.getElementById('cardsContainer');
    const catalogStyle = catalog ? getComputedStyle(catalog) : null;
    return {
      hash: window.location.hash,
      path: window.location.pathname,
      kpBootAdmin: document.documentElement.classList.contains('kp-boot-admin'),
      kpBootPdp: document.documentElement.classList.contains('kp-boot-pdp'),
      catalogHiddenClass: catalog ? catalog.classList.contains('hidden') : null,
      catalogDisplayNone: catalogStyle ? catalogStyle.display === 'none' : null,
      pdpHidden: pdp ? pdp.classList.contains('hidden') : null,
      adminHidden: admin ? admin.classList.contains('hidden') : null,
      cardCount: cards ? cards.querySelectorAll('.prop-card').length : 0,
      pdpTitle: (document.getElementById('pdpHeaderTitle') || {}).textContent || '',
    };
  });
}

function assertCatalogSuppressed(ui, label) {
  assert.equal(
    ui.catalogHiddenClass || ui.catalogDisplayNone,
    true,
    `${label}: catalog must be hidden/suppressed`,
  );
  assert.equal(ui.cardCount, 0, `${label}: no homepage cards on first paint`);
}

test('TC-ADM-010b #admin (no slash) suppresses catalog boot', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const catalogApi = trackCatalogApiRequests(page);
    await page.goto(`${BASE_URL}/#admin`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => {
      const admin = document.getElementById('adminPortalScreenSection');
      return admin && !admin.classList.contains('hidden');
    }, { timeout: 30000 });
    await new Promise(r => setTimeout(r, 400));
    const ui = await readBootUi(page);
    assertCatalogSuppressed(ui, '#admin');
    assert.equal(ui.kpBootAdmin || ui.adminHidden === false, true);
    assert.equal(catalogApi.urls.length, 0, `catalog API on #admin: ${catalogApi.urls.join(', ')}`);
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});

test('TC-ADM-011 /admin-portal path suppresses catalog API boot', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const catalogApi = trackCatalogApiRequests(page);
    await page.goto(`${BASE_URL}/admin-portal`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => {
      const admin = document.getElementById('adminPortalScreenSection');
      return admin && !admin.classList.contains('hidden');
    }, { timeout: 30000 });
    await new Promise(r => setTimeout(r, 400));
    const ui = await readBootUi(page);
    assert.match(ui.path, /admin-portal/);
    assertCatalogSuppressed(ui, '/admin-portal');
    assert.equal(ui.adminHidden, false, 'admin screen visible on /admin-portal');
    assert.equal(catalogApi.urls.length, 0, `catalog API on /admin-portal: ${catalogApi.urls.join(', ')}`);
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});

test('TC-PDP-010 #/property/:id suppresses homepage cards on first paint', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.goto(`${BASE_URL}/#/property/5956603`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    const early = await readBootUi(page);
    assert.match(early.hash, /property\/5956603/);
    assertCatalogSuppressed(early, 'property deep-link early');
    assert.equal(early.kpBootPdp || early.catalogDisplayNone, true);

    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      const title = document.getElementById('pdpHeaderTitle');
      return (
        pdp &&
        !pdp.classList.contains('hidden') &&
        !document.documentElement.classList.contains('kp-boot-pdp') &&
        title &&
        title.textContent &&
        !/Loading/i.test(title.textContent)
      );
    }, { timeout: 90000 });

    const late = await readBootUi(page);
    assert.equal(late.kpBootPdp, false);
    assert.equal(late.pdpHidden, false);
    assert.equal(late.catalogHiddenClass || late.catalogDisplayNone, true);
  } finally {
    await browser.close();
  }
});

test('TC-PDP-011 missing property deep-link restores catalog after miss', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.goto(`${BASE_URL}/#/property/___missing_deeplink_999999999___`, {
      waitUntil: 'domcontentloaded',
      timeout: 60000,
    });
    await page.waitForFunction(() => {
      const catalog = document.getElementById('catalogViewSection');
      const bootGone = !document.documentElement.classList.contains('kp-boot-pdp');
      return bootGone && catalog && !catalog.classList.contains('hidden');
    }, { timeout: 90000 });
    const ui = await readBootUi(page);
    assert.equal(ui.kpBootPdp, false, 'boot guard cleared after miss');
    assert.equal(ui.catalogHiddenClass, false, 'catalog restored after missing id');
  } finally {
    await browser.close();
  }
});

test('TC-PDP-012 leaving property hash restores catalog without admin flash', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.goto(`${BASE_URL}/#/property/5956603`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      return pdp && !pdp.classList.contains('hidden') && !document.documentElement.classList.contains('kp-boot-pdp');
    }, { timeout: 90000 });

    await page.evaluate(() => {
      history.pushState('', document.title, window.location.pathname + window.location.search);
      window.dispatchEvent(new HashChangeEvent('hashchange'));
    });

    await page.waitForFunction(() => {
      const catalog = document.getElementById('catalogViewSection');
      const pdp = document.getElementById('propertyDetailViewSection');
      return catalog && !catalog.classList.contains('hidden') && pdp && pdp.classList.contains('hidden');
    }, { timeout: 30000 });

    const ui = await readBootUi(page);
    assert.equal(ui.kpBootPdp, false);
    assert.equal(ui.kpBootAdmin, false);
    assert.equal(ui.catalogHiddenClass, false);
    assert.equal(ui.pdpHidden, true);
  } finally {
    await browser.close();
  }
});

test('TC-PDP-013 property → #/admin switches without catalog flash', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const catalogApi = trackCatalogApiRequests(page);
    await page.goto(`${BASE_URL}/#/property/5956603`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      return pdp && !pdp.classList.contains('hidden');
    }, { timeout: 90000 });
    catalogApi.urls.length = 0;

    await page.evaluate(() => {
      window.location.hash = '#/admin';
    });
    await page.waitForFunction(() => {
      const admin = document.getElementById('adminPortalScreenSection');
      return admin && !admin.classList.contains('hidden');
    }, { timeout: 30000 });

    const ui = await readAdminBootUiState(page);
    assert.equal(ui.catalogHidden, true);
    assert.equal(ui.adminHidden, false);
    assert.equal(catalogApi.urls.length, 0, `switch to admin must not re-fetch catalog: ${catalogApi.urls.join(', ')}`);
    catalogApi.detach();
  } finally {
    await browser.close();
  }
});
