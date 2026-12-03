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
const BASE_URL = 'http://localhost:8001/';

async function runTestSuite() {
  console.log('====================================================');
  console.log('🚀 BANKAUCTION.AI ADVANCED E2E BROWSER TEST SUITE');
  console.log('Testing against: ' + BASE_URL);
  console.log('====================================================\n');

  const testResults = [];
  const logTest = (name, passed, details = '') => {
    testResults.push({ name, passed, details });
    const mark = passed ? '✅ PASS' : '❌ FAIL';
    console.log(`${mark} | ${name}${details ? ' - ' + details : ''}`);
  };

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1440,900']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });

  const consoleErrors = [];
  const failedRequests = [];

  page.on('pageerror', err => consoleErrors.push(err.message));
  page.on('response', res => {
    if (res.status() >= 400 && !res.url().includes('favicon.ico')) {
      failedRequests.push(`${res.status()} ${res.url()}`);
    }
  });

  try {
    // -------------------------------------------------------------
    // TEST 1: Page Load & Network/Console Health Check
    // -------------------------------------------------------------
    const response = await page.goto(BASE_URL, { waitUntil: 'networkidle2', timeout: 30000 });
    const statusCode = response.status();
    logTest('Test 1: HTTP Initial Response', statusCode === 200, `HTTP ${statusCode}`);

    await new Promise(r => setTimeout(r, 600));
    logTest('Test 1b: Zero Console Errors on Load', consoleErrors.length === 0, `${consoleErrors.length} errors found`);
    logTest('Test 1c: Zero Failed Network Requests', failedRequests.length === 0, `${failedRequests.length} failed`);

    // -------------------------------------------------------------
    // TEST 2: Header Brand & Stats Consistency Check
    // -------------------------------------------------------------
    const statsData = await page.evaluate(() => {
      return {
        brand: document.querySelector('header span')?.textContent?.trim(),
        totalBadge: document.getElementById('navLiveBadgeText')?.textContent?.trim(),
        activeAuctions: document.getElementById('statTotalProps')?.textContent?.trim(),
        directBankKeys: document.getElementById('statPhysical')?.textContent?.trim(),
        foundPill: document.getElementById('propCountPill')?.textContent?.trim()
      };
    });
    const statsConsistent = statsData.totalBadge === '52 Verified Live' &&
                            statsData.activeAuctions === '52 Verified Live' &&
                            statsData.directBankKeys === '10 Direct Bank Keys';
    logTest('Test 2: Header & Market Stats Integrity', statsConsistent, JSON.stringify(statsData));

    // -------------------------------------------------------------
    // TEST 3: Exhaustive Category & Possession Filter Tests
    // -------------------------------------------------------------
    const filterMatrix = [
      { key: 'all', expected: 52 },
      { key: 'physical', expected: 10 },
      { key: 'symbolic', expected: 42 },
      { key: 'residential', expected: 35 },
      { key: 'commercial', expected: 7 },
      { key: 'land', expected: 10 },
      { key: 'under20', expectedCountGte: 1 },
      { key: '20to50', expectedCountGte: 1 }
    ];

    let allFiltersPassed = true;
    for (const f of filterMatrix) {
      await page.evaluate((k) => window.setFilter(k), f.key);
      await new Promise(r => setTimeout(r, 100));
      const count = await page.evaluate(() => filteredProperties.length);
      const isOk = f.expected !== undefined ? count === f.expected : count >= f.expectedCountGte;
      if (!isOk) allFiltersPassed = false;
    }
    await page.evaluate(() => window.setFilter('all'));
    logTest('Test 3: Disjoint Category & Possession Filters', allFiltersPassed, 'Checked 8 filter variants');

    // -------------------------------------------------------------
    // TEST 4: Search Input Functionality
    // -------------------------------------------------------------
    await page.type('#searchInput', 'Paldi');
    await new Promise(r => setTimeout(r, 300));
    const searchResultCount = await page.evaluate(() => filteredProperties.length);
    const searchFound = searchResultCount >= 1;
    logTest('Test 4: Locality Search Bar ("Paldi")', searchFound, `Found ${searchResultCount} properties`);
    await page.evaluate(() => {
      document.getElementById('searchInput').value = '';
      window.handleSearch('');
    });
    await new Promise(r => setTimeout(r, 200));

    // -------------------------------------------------------------
    // TEST 5: Sort Modes Check (Ascending vs Descending Price)
    // -------------------------------------------------------------
    await page.select('#sortSelect', 'price_asc');
    await new Promise(r => setTimeout(r, 200));
    const firstLow = await page.evaluate(() => filteredProperties[0]?.reservePrice);
    await page.select('#sortSelect', 'price_desc');
    await new Promise(r => setTimeout(r, 200));
    const firstHigh = await page.evaluate(() => filteredProperties[0]?.reservePrice);
    await page.select('#sortSelect', 'featured');
    logTest('Test 5: Price Sorting Engine', firstLow !== firstHigh, `Low: ${firstLow} | High: ${firstHigh}`);

    // -------------------------------------------------------------
    // TEST 6: Card Thumbnail Switching Interaction
    // -------------------------------------------------------------
    const thumbInteraction = await page.evaluate(() => {
      const card = document.querySelector('.prop-card');
      const auctionId = card.id.replace('prop-card-', '');
      const hero = document.getElementById(`heroImg_${auctionId}`);
      const initialSrc = hero ? hero.src : '';
      const thumbBtns = card.querySelectorAll('.thumb-scroll button');
      if (thumbBtns.length > 1) {
        thumbBtns[1].click();
      }
      const switchedSrc = hero ? hero.src : '';
      return { initialSrc, switchedSrc, switched: initialSrc !== switchedSrc };
    });
    logTest('Test 6: Card Thumbnail Ribbon Switching', thumbInteraction.switched, 'Hero photo switched on thumb click');

    // -------------------------------------------------------------
    // TEST 7: Detail Modal & SARFAESI Financial Engine
    // -------------------------------------------------------------
    await page.evaluate(() => window.openDetailModal('891198'));
    await new Promise(r => setTimeout(r, 500));
    const detailData = await page.evaluate(() => {
      return {
        title: document.getElementById('modalTitle')?.textContent?.trim(),
        price: document.getElementById('modalPrice')?.textContent?.trim(),
        jantriBench: document.getElementById('modalJantriBenchmark')?.textContent?.trim(),
        jantriVal: document.getElementById('modalJantriValue')?.textContent?.trim(),
        day1: document.getElementById('modalDay1Amount')?.textContent?.trim(),
        day15: document.getElementById('modalDay15Amount')?.textContent?.trim(),
        handover: document.getElementById('modalHandoverDays')?.textContent?.trim(),
        thumbs: document.querySelectorAll('#detailThumbStrip button').length
      };
    });
    const detailValid = detailData.jantriBench.includes('₹') &&
                        detailData.jantriVal.includes('₹') &&
                        detailData.day1.includes('₹') &&
                        detailData.day15.includes('₹') &&
                        detailData.thumbs >= 4;
    logTest('Test 7: Detail Modal & SARFAESI Jantri/Capital Engine', detailValid, `Jantri: ${detailData.jantriVal} | Day1: ${detailData.day1}`);
    await page.evaluate(() => window.closeDetailModal());
    await new Promise(r => setTimeout(r, 300));

    // -------------------------------------------------------------
    // TEST 8: GIS Leaflet Map & Pin Clustering Check
    // -------------------------------------------------------------
    await page.click('#viewMapBtn');
    await new Promise(r => setTimeout(r, 1200));
    const mapMetrics = await page.evaluate(() => {
      return {
        pinsRendered: document.querySelectorAll('.custom-gis-pin').length,
        pinCountBadge: document.getElementById('gisPinCountBadge')?.textContent?.trim(),
        corridorButtons: document.querySelectorAll('.corridor-btn').length
      };
    });
    const mapOk = mapMetrics.pinsRendered === 52 && mapMetrics.pinCountBadge === '52';
    logTest('Test 8: Leaflet GIS Map & Micro-Market Corridors', mapOk, `${mapMetrics.pinsRendered} GPS pins mapped`);
    await page.click('#viewGridBtn');
    await new Promise(r => setTimeout(r, 400));

    // -------------------------------------------------------------
    // TEST 9: Scraper Console Live SSE Delta Stream
    // -------------------------------------------------------------
    await page.evaluate(() => {
      window.toggleScraperConsole();
      window.triggerScraper();
    });
    await new Promise(r => setTimeout(r, 1500));
    const sseLines = await page.evaluate(() => {
      const output = document.getElementById('consoleLogOutput')?.innerText || '';
      return output.split('\n').filter(Boolean).length;
    });
    logTest('Test 9: Live Scraper SSE EventStream (/api/scrape/stream)', sseLines >= 4, `${sseLines} streamed log lines`);
    await page.evaluate(() => window.toggleScraperConsole());

    // -------------------------------------------------------------
    // TEST 10: AI Chatbot Advisor Grounding & "View Card" Jump
    // -------------------------------------------------------------
    await page.click('#aiChatToggleBtn');
    await new Promise(r => setTimeout(r, 400));
    await page.type('#aiChatInput', 'symbloic');
    await page.click('#aiChatSendBtn');
    await page.waitForFunction(
      () => document.querySelectorAll('#aiChatMessages button').length > 2,
      { timeout: 30000 }
    );
    await new Promise(r => setTimeout(r, 500));

    const chatViewCardResult = await page.evaluate(() => {
      const viewCardBtns = Array.from(document.querySelectorAll('#aiChatMessages button'))
        .filter(b => b.textContent.trim() === 'View Card');
      if (viewCardBtns.length === 0) return { error: 'No View Card buttons' };
      viewCardBtns[0].click();
      return { clicked: true };
    });
    await new Promise(r => setTimeout(r, 500));

    const cardHighlightState = await page.evaluate(() => {
      const highlighted = document.querySelector('.prop-card.ring-emerald-500');
      return {
        hasHighlight: !!highlighted,
        id: highlighted ? highlighted.id : null,
        top: highlighted ? highlighted.getBoundingClientRect().top : null
      };
    });
    const chatOk = chatViewCardResult.clicked && cardHighlightState.hasHighlight;
    logTest('Test 10: AI Chat CoT Intent Parsing & "View Card" Highlight', chatOk, `Target: ${cardHighlightState.id} at viewport top ${Math.round(cardHighlightState.top || 0)}px`);

    // -------------------------------------------------------------
    // TEST 11: Dark Mode Contrast Test
    // -------------------------------------------------------------
    await page.click('#themeToggleBtn');
    await new Promise(r => setTimeout(r, 300));
    const darkContrast = await page.evaluate(() => {
      const title = document.querySelector('.prop-card h3');
      const price = document.querySelector('.prop-card .text-2xl');
      return {
        titleColor: title ? getComputedStyle(title).color : '',
        priceColor: price ? getComputedStyle(price).color : ''
      };
    });
    const isDarkContrastWhite = darkContrast.titleColor === 'rgb(255, 255, 255)' &&
                                darkContrast.priceColor === 'rgb(255, 255, 255)';
    logTest('Test 11: Dark Mode High-Contrast Verification', isDarkContrastWhite, `Title & Price colors: ${darkContrast.titleColor}`);
    await page.click('#themeToggleBtn'); // Reset to light

    // -------------------------------------------------------------
    // TEST 12: Mobile Viewport 375x812 Responsiveness
    // -------------------------------------------------------------
    await page.setViewport({ width: 375, height: 812, isMobile: true });
    await page.evaluate(() => window.scrollTo(0, 0));
    await new Promise(r => setTimeout(r, 400));
    const mobileMetrics = await page.evaluate(() => {
      return {
        innerWidth: window.innerWidth,
        scrollWidth: document.documentElement.scrollWidth,
        overflowX: document.documentElement.scrollWidth > window.innerWidth
      };
    });
    logTest('Test 12: Mobile 375px Viewport Audit (Zero Overflow)', !mobileMetrics.overflowX, `innerWidth=${mobileMetrics.innerWidth}, scrollWidth=${mobileMetrics.scrollWidth}`);

    // Summary
    console.log('\n====================================================');
    const passedCount = testResults.filter(t => t.passed).length;
    console.log(`🎯 TEST SUITE COMPLETE: ${passedCount}/${testResults.length} TESTS PASSED`);
    console.log('====================================================\n');

  } catch (err) {
    console.error('Unhandled error during test suite execution:', err);
  } finally {
    await browser.close();
  }
}

runTestSuite();
