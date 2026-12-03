// Browser E2E: #/property/:id must not flash the homepage catalog first.
// E2E_BASE_URL=http://127.0.0.1:8001 CHROME_PATH=... node --test frontend/tests/e2e
const test = require('node:test');
const assert = require('node:assert/strict');
const {
  BASE_URL,
  e2eSkipReason,
  launchBrowser,
} = require('./_e2e_helpers');

const SKIP = e2eSkipReason();

async function readPdpBootUiState(page) {
  return page.evaluate(() => {
    const catalog = document.getElementById('catalogViewSection');
    const pdp = document.getElementById('propertyDetailViewSection');
    const cards = document.getElementById('cardsContainer');
    return {
      hash: window.location.hash,
      kpBootPdp: document.documentElement.classList.contains('kp-boot-pdp'),
      catalogHidden: catalog ? catalog.classList.contains('hidden') : null,
      catalogDisplayNone: catalog ? getComputedStyle(catalog).display === 'none' : null,
      pdpHidden: pdp ? pdp.classList.contains('hidden') : null,
      cardCount: cards ? cards.querySelectorAll('.prop-card').length : 0,
      pdpTitle: (document.getElementById('pdpHeaderTitle') || {}).textContent || '',
    };
  });
}

test('property deep-link hides catalog on first paint before homepage cards', { skip: SKIP, timeout: 120000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    // Capture earliest UI after document_start scripts + first paint opportunity.
    await page.goto(`${BASE_URL}/#/property/5956603`, { waitUntil: 'domcontentloaded', timeout: 60000 });

    const early = await readPdpBootUiState(page);
    assert.match(early.hash, /#\/?property\/5956603/);
    assert.equal(early.catalogHidden || early.catalogDisplayNone, true, 'catalog must be hidden on property deep-link boot');
    assert.equal(
      early.kpBootPdp || early.catalogDisplayNone,
      true,
      'kp-boot-pdp (or CSS hide) should suppress homepage flash',
    );
    assert.equal(early.cardCount, 0, 'homepage property cards must not paint before PDP boot');

    // Wait until PDP resolves (catalog fetch + optional dossier).
    await page.waitForFunction(
      () => {
        const pdp = document.getElementById('propertyDetailViewSection');
        const title = document.getElementById('pdpHeaderTitle');
        const bootGone = !document.documentElement.classList.contains('kp-boot-pdp');
        return pdp && !pdp.classList.contains('hidden') && bootGone && title && title.textContent && !/Loading/i.test(title.textContent);
      },
      { timeout: 90000 },
    );

    const late = await readPdpBootUiState(page);
    assert.equal(late.kpBootPdp, false, 'boot guard should clear after PDP opens');
    assert.equal(late.catalogHidden || late.catalogDisplayNone, true, 'catalog stays hidden while PDP is open');
    assert.equal(late.pdpHidden, false, 'PDP section should be visible');
  } finally {
    await browser.close();
  }
});
