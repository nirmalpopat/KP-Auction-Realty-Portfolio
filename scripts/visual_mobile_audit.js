const path = require('path');
const fs = require('fs');
const puppeteer = require(path.join(__dirname, '..', 'frontend', 'node_modules', 'puppeteer-core'));

const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const ARTIFACT_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\80da74c4-ee84-44ea-b00a-3939c415b61e';
const URL = 'http://localhost:8001';

async function runVisualAudit(prefix = 'before') {
  const browser = await puppeteer.launch({
    executablePath: CHROME_PATH,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=390,844']
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({
      width: 390,
      height: 844,
      isMobile: true,
      hasTouch: true,
      deviceScaleFactor: 2
    });

    console.log(`[VisualAudit] Opening ${URL} at 390x844 (isMobile: true)...`);
    await page.goto(URL, { waitUntil: 'networkidle2', timeout: 30000 });
    await new Promise(r => setTimeout(r, 1200));

    const catalogMetrics = await page.evaluate(() => {
      const winWidth = window.innerWidth;
      const docWidth = document.documentElement.scrollWidth;
      const bodyWidth = document.body.scrollWidth;
      const mainRect = document.querySelector('main')?.getBoundingClientRect();
      const headerRect = document.querySelector('header')?.getBoundingClientRect();
      const firstCardRect = document.querySelector('.prop-card')?.getBoundingClientRect();

      const culprits = [];
      document.querySelectorAll('*').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width > 392 || r.right > 392) {
          culprits.push({
            tag: el.tagName,
            id: el.id || '',
            cls: (el.className && typeof el.className === 'string') ? el.className.slice(0, 60) : '',
            width: Math.round(r.width),
            right: Math.round(r.right)
          });
        }
      });

      return {
        winWidth,
        docWidth,
        bodyWidth,
        mainWidth: mainRect ? Math.round(mainRect.width) : null,
        headerWidth: headerRect ? Math.round(headerRect.width) : null,
        firstCardTop: firstCardRect ? Math.round(firstCardRect.top) : null,
        firstCardWidth: firstCardRect ? Math.round(firstCardRect.width) : null,
        culpritsCount: culprits.length,
        topCulprits: culprits.slice(0, 12)
      };
    });

    console.log(`[VisualAudit] (${prefix}) Catalog Metrics:`, JSON.stringify(catalogMetrics, null, 2));

    const catalogTopPath = path.join(ARTIFACT_DIR, `${prefix}_mobile_catalog_top.png`);
    await page.screenshot({ path: catalogTopPath, fullPage: false });

    // Scroll down to cards
    await page.evaluate(() => {
      const card = document.querySelector('.prop-card');
      if (card) card.scrollIntoView({ behavior: 'instant', block: 'start' });
    });
    await new Promise(r => setTimeout(r, 400));
    const catalogCardsPath = path.join(ARTIFACT_DIR, `${prefix}_mobile_catalog_cards.png`);
    await page.screenshot({ path: catalogCardsPath, fullPage: false });

    // Open PDP for first property
    await page.evaluate(() => {
      const card = document.querySelector('.prop-card');
      if (card) card.click();
    });
    await new Promise(r => setTimeout(r, 1200));

    const pdpMetrics = await page.evaluate(() => {
      const winWidth = window.innerWidth;
      const docWidth = document.documentElement.scrollWidth;
      const bodyWidth = document.body.scrollWidth;
      const pdpRect = document.getElementById('propertyDetailViewSection')?.getBoundingClientRect();

      const culprits = [];
      document.querySelectorAll('#propertyDetailViewSection *').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width > 392 || r.right > 392) {
          culprits.push({
            tag: el.tagName,
            id: el.id || '',
            cls: (el.className && typeof el.className === 'string') ? el.className.slice(0, 60) : '',
            width: Math.round(r.width),
            right: Math.round(r.right)
          });
        }
      });

      return {
        winWidth,
        docWidth,
        bodyWidth,
        pdpWidth: pdpRect ? Math.round(pdpRect.width) : null,
        culpritsCount: culprits.length,
        topCulprits: culprits.slice(0, 15)
      };
    });

    console.log(`[VisualAudit] (${prefix}) PDP Metrics:`, JSON.stringify(pdpMetrics, null, 2));

    const pdpTopPath = path.join(ARTIFACT_DIR, `${prefix}_mobile_pdp_top.png`);
    await page.screenshot({ path: pdpTopPath, fullPage: false });

    // Scroll to middle of PDP (Deep Dossier & Boundaries)
    await page.evaluate(() => {
      const el = document.getElementById('pdpSecDeepDossier');
      if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
    });
    await new Promise(r => setTimeout(r, 500));
    const pdpMidPath = path.join(ARTIFACT_DIR, `${prefix}_mobile_pdp_mid.png`);
    await page.screenshot({ path: pdpMidPath, fullPage: false });

    // Scroll to Bidding Simulator & Map
    await page.evaluate(() => {
      const el = document.getElementById('pdpSecBiddingSim');
      if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
    });
    await new Promise(r => setTimeout(r, 600));
    const pdpSimPath = path.join(ARTIFACT_DIR, `${prefix}_mobile_pdp_sim.png`);
    await page.screenshot({ path: pdpSimPath, fullPage: false });

    console.log(`[VisualAudit] Saved screenshots for (${prefix}) to ${ARTIFACT_DIR}`);
  } finally {
    await browser.close();
  }
}

const argPrefix = process.argv[2] || 'before';
runVisualAudit(argPrefix).catch(err => {
  console.error(err);
  process.exit(1);
});
