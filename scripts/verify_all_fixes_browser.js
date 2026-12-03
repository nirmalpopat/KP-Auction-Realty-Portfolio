const fs = require('fs');
const path = require('path');

let puppeteer;
const candidatePuppeteerPaths = [
  path.resolve(__dirname, 'node_modules/puppeteer-core'),
  'puppeteer-core'
];
for (const p of candidatePuppeteerPaths) {
  try {
    puppeteer = require(p);
    break;
  } catch (e) {}
}
if (!puppeteer) throw new Error('puppeteer-core not found in candidates');

const ARTIFACT_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\dc6f9fe4-1365-4d38-95ce-16c1bd9e374d';

(async () => {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1440,900']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });

  const consoleErrors = [];
  const failedRequests = [];

  page.on('pageerror', err => consoleErrors.push('PAGEERROR: ' + err.message));
  page.on('response', res => {
    if (res.status() >= 400) {
      failedRequests.push(`${res.status()} ${res.url()}`);
    }
  });

  console.log('1. Loading http://localhost:8001/ ...');
  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2', timeout: 30000 });
  await new Promise(r => setTimeout(r, 800));

  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_1_landing.png') });

  // Verify stats & filter counts
  const filterTest = await page.evaluate(() => {
    const results = {};
    const filters = ['all', 'physical', 'symbolic', 'residential', 'commercial', 'land'];
    for (const f of filters) {
      setFilter(f);
      results[f] = filteredProperties.length;
    }
    setFilter('all');
    return results;
  });
  console.log('2. Filter Counts:', JSON.stringify(filterTest));

  // Verify Dark Mode contrast
  console.log('3. Testing Dark Mode contrast...');
  await page.click('#themeToggleBtn');
  await page.evaluate(() => window.scrollTo(0, 380));
  await new Promise(r => setTimeout(r, 400));
  const darkCheck = await page.evaluate(() => {
    const card = document.querySelector('.prop-card');
    const title = card.querySelector('h3');
    const price = card.querySelector('.text-2xl');
    return {
      isDark: document.documentElement.classList.contains('dark'),
      cardBg: getComputedStyle(card).backgroundColor,
      titleColor: getComputedStyle(title).color,
      priceColor: getComputedStyle(price).color
    };
  });
  console.log('   Dark Mode Styles:', JSON.stringify(darkCheck));
  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_2_dark_mode.png') });
  // Switch back to Light Mode
  await page.click('#themeToggleBtn');
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 300));

  // Verify Detail Modal (Jantri, 24h Capital Flow, Gallery Deduplication)
  console.log('4. Testing Detail Modal (#891198)...');
  await page.evaluate(() => window.openDetailModal('891198'));
  await new Promise(r => setTimeout(r, 500));
  const modalCheck = await page.evaluate(() => ({
    title: document.getElementById('modalTitle')?.textContent?.trim(),
    price: document.getElementById('modalPrice')?.textContent?.trim(),
    jantriBench: document.getElementById('modalJantriBenchmark')?.textContent?.trim(),
    jantriVal: document.getElementById('modalJantriValue')?.textContent?.trim(),
    day1: document.getElementById('modalDay1Amount')?.textContent?.trim(),
    day15: document.getElementById('modalDay15Amount')?.textContent?.trim(),
    handover: document.getElementById('modalHandoverDays')?.textContent?.trim(),
    thumbCount: document.querySelectorAll('#detailThumbStrip button').length
  }));
  console.log('   Detail Modal Values:', JSON.stringify(modalCheck));
  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_3_detail_modal.png') });
  await page.evaluate(() => window.closeDetailModal());
  await new Promise(r => setTimeout(r, 300));

  // Verify GIS Map View
  console.log('5. Testing GIS Map View...');
  await page.click('#viewMapBtn');
  await new Promise(r => setTimeout(r, 1500));
  const mapCheck = await page.evaluate(() => ({
    pinCount: document.querySelectorAll('.custom-gis-pin').length,
    badgeCount: document.getElementById('gisPinCountBadge')?.textContent?.trim()
  }));
  console.log('   GIS Map Check:', JSON.stringify(mapCheck));
  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_4_gis_map.png') });
  await page.click('#viewGridBtn');
  await new Promise(r => setTimeout(r, 400));

  // Verify Scraper Console SSE Stream
  console.log('6. Testing Scraper Console SSE (/api/scrape/stream)...');
  await page.evaluate(() => {
    window.toggleScraperConsole();
    window.triggerScraper();
  });
  await new Promise(r => setTimeout(r, 1400));
  const scraperLog = await page.evaluate(() => document.getElementById('consoleLogOutput')?.innerText?.trim());
  console.log('   Scraper Log Lines:', scraperLog.split('\n').length);
  await page.evaluate(() => window.toggleScraperConsole());

  // Verify Chatbot "symbloic" + "View Card"
  console.log('7. Testing Chatbot "symbloic" + "View Card" click...');
  await page.click('#aiChatToggleBtn');
  await new Promise(r => setTimeout(r, 400));
  await page.type('#aiChatInput', 'symbloic');
  await page.click('#aiChatSendBtn');
  await page.waitForFunction(
    () => document.querySelectorAll('#aiChatMessages button').length > 2,
    { timeout: 15000 }
  );
  await new Promise(r => setTimeout(r, 400));

  const viewCardCheck = await page.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('#aiChatMessages button')).filter(b => b.textContent.trim() === 'View Card');
    if (btns.length === 0) return { error: 'No View Card button found' };
    const firstOnclick = btns[0].getAttribute('onclick');
    btns[0].click();
    return { count: btns.length, firstOnclick };
  });
  await new Promise(r => setTimeout(r, 600));
  const highlightCheck = await page.evaluate(() => {
    const highlighted = document.querySelector('.prop-card.ring-emerald-500');
    const chatHidden = document.getElementById('aiChatWindow').classList.contains('hidden');
    return {
      foundHighlightedCard: !!highlighted,
      highlightedId: highlighted ? highlighted.id : null,
      chatAutoClosedIfOverlapping: chatHidden,
      rect: highlighted ? highlighted.getBoundingClientRect().toJSON() : null
    };
  });
  console.log('   Chatbot View Card Check:', JSON.stringify({ viewCardCheck, highlightCheck }));
  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_5_chat_view_card.png') });

  // Verify Mobile 375x812 Viewport
  console.log('8. Testing Mobile 375x812 Viewport...');
  await page.setViewport({ width: 375, height: 812, isMobile: true });
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 500));
  const mobileCheck = await page.evaluate(() => ({
    innerWidth: window.innerWidth,
    scrollWidth: document.documentElement.scrollWidth,
    hasHorizontalOverflow: document.documentElement.scrollWidth > window.innerWidth
  }));
  console.log('   Mobile Viewport Check:', JSON.stringify(mobileCheck));
  await page.screenshot({ path: path.join(ARTIFACT_DIR, 'qa_fixed_6_mobile.png') });

  console.log('9. Console Errors:', consoleErrors.length, consoleErrors);
  console.log('10. Failed HTTP Requests:', failedRequests.length, failedRequests);

  await browser.close();
})();
