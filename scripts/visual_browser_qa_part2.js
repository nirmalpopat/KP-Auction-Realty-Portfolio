const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

const ARTIFACT_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\dc6f9fe4-1365-4d38-95ce-16c1bd9e374d';

function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

async function runVisualQAPart2() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });

  const pageErrors = [];
  const consoleErrors = [];
  page.on('pageerror', err => pageErrors.push(err.toString()));
  page.on('console', msg => {
    if (msg.type() === 'error') consoleErrors.push(msg.text());
  });

  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
  await sleep(500);

  // 1. Inspect all buttons in the top area and sub-navigation
  const navButtons = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('button')).map(b => ({
      id: b.id,
      text: b.innerText.trim().replace(/\s+/g, ' '),
      onclick: b.getAttribute('onclick')
    })).filter(b => b.onclick || b.id);
  });
  console.log('--- All Interactive Buttons on Page ---');
  navButtons.slice(0, 25).forEach(b => console.log(`  id="${b.id}" | onclick="${b.onclick}" | text="${b.text}"`));

  // 2. Test clicking "Ahmedabad GIS Map LIVE" button if it exists
  console.log('\n--- Testing GIS Map Tab ---');
  const mapBtnInfo = await page.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('button'));
    const mapBtn = btns.find(b => b.innerText.includes('GIS Map'));
    if (mapBtn) {
      mapBtn.click();
      return { found: true, onclick: mapBtn.getAttribute('onclick'), text: mapBtn.innerText.trim() };
    }
    return { found: false };
  });
  console.log('GIS Map Button:', mapBtnInfo);
  await sleep(1000);
  const shotMap = path.join(ARTIFACT_DIR, 'qa_5_gis_map.png');
  await page.screenshot({ path: shotMap });
  console.log('Saved screenshot 5 (GIS Map):', shotMap);

  // Switch back to Grid Catalog if needed
  await page.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('button'));
    const gridBtn = btns.find(b => b.innerText.includes('Grid Catalog'));
    if (gridBtn) gridBtn.click();
  });
  await sleep(400);

  // 3. Test ">_ Engine" (Scraper Console Drawer) and clicking "Run Scraper"
  console.log('\n--- Testing Scraper Engine Drawer ---');
  await page.evaluate(() => toggleScraperConsole());
  await sleep(400);
  const shotScraper = path.join(ARTIFACT_DIR, 'qa_6_scraper_drawer.png');
  await page.screenshot({ path: shotScraper });
  console.log('Saved screenshot 6 (Scraper Drawer):', shotScraper);

  // Close scraper drawer
  await page.evaluate(() => toggleScraperConsole());
  await sleep(300);

  // 4. Test Detail Modal (#detailModal) Visuals
  console.log('\n--- Testing Detail Modal (#detailModal) ---');
  await page.evaluate(() => {
    const firstId = allProperties[0]?.auctionId;
    openDetailModal(firstId);
  });
  await sleep(500);
  const shotDetail = path.join(ARTIFACT_DIR, 'qa_7_detail_modal.png');
  await page.screenshot({ path: shotDetail });
  console.log('Saved screenshot 7 (Detail Modal):', shotDetail);

  // Also test Detail Modal in Dark Mode!
  await page.evaluate(() => toggleTheme());
  await sleep(300);
  const shotDetailDark = path.join(ARTIFACT_DIR, 'qa_8_detail_modal_dark.png');
  await page.screenshot({ path: shotDetailDark });
  console.log('Saved screenshot 8 (Detail Modal in Dark Mode):', shotDetailDark);
  await page.evaluate(() => {
    toggleTheme();
    closeDetailModal();
  });
  await sleep(300);

  // 5. Test Mobile Viewport (375x812) Visuals
  console.log('\n--- Testing Mobile Viewport (375x812) ---');
  await page.setViewport({ width: 375, height: 812 });
  await sleep(500);
  const shotMobile = path.join(ARTIFACT_DIR, 'qa_9_mobile.png');
  await page.screenshot({ path: shotMobile });
  console.log('Saved screenshot 9 (Mobile Viewport):', shotMobile);

  console.log('\nPage Errors:', pageErrors);
  console.log('Console Errors:', consoleErrors);

  await browser.close();
}

runVisualQAPart2().catch(console.error);
