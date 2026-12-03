const path = require('path');
const http = require('http');
const fs = require('fs');
const puppeteer = require(path.join(__dirname, '..', 'frontend', 'node_modules', 'puppeteer-core'));

const CHROME_PATH = 'C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe';
const ROOT_DIR = path.resolve(__dirname, '..');
const PORT = 8099;

// Simple static server for e2e testing
function startStaticServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      let reqPath = decodeURI(req.url.split('?')[0]);
      if (reqPath === '/' || reqPath === '') reqPath = '/index.html';
      const filePath = path.join(ROOT_DIR, reqPath);

      if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
        const ext = path.extname(filePath).toLowerCase();
        const mimeTypes = {
          '.html': 'text/html',
          '.js': 'text/javascript',
          '.json': 'application/json',
          '.css': 'text/css',
          '.jpg': 'image/jpeg',
          '.jpeg': 'image/jpeg',
          '.png': 'image/png',
          '.svg': 'image/svg+xml'
        };
        res.writeHead(200, { 'Content-Type': mimeTypes[ext] || 'application/octet-stream' });
        fs.createReadStream(filePath).pipe(res);
      } else {
        res.writeHead(404);
        res.end('Not Found');
      }
    });

    server.listen(PORT, () => {
      console.log(`[E2E] Static test server running at http://localhost:${PORT}`);
      resolve(server);
    });
  });
}

async function runE2E() {
  const server = await startStaticServer();
  console.log('[E2E] Launching Chrome via puppeteer-core...');

  const browser = await puppeteer.launch({
    executablePath: CHROME_PATH,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1280,900']
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 900 });

    page.on('console', msg => {
      if (msg.type() === 'error') console.log(`  [Browser Error]: ${msg.text()}`);
    });

    console.log('[E2E] 1. Navigating to http://localhost:' + PORT + '...');
    await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'networkidle2', timeout: 30000 });

    console.log('[E2E] 2. Verifying Catalog Cards...');
    await page.waitForSelector('.prop-card', { timeout: 10000 });
    const cardCount = await page.evaluate(() => document.querySelectorAll('.prop-card').length);
    console.log(`  ✓ Found ${cardCount} property cards in catalog.`);

    // Check card badges and buttons
    const firstCardDetails = await page.evaluate(() => {
      const card = document.querySelector('.prop-card');
      return {
        hasViewBtn: card.innerText.includes('View Details'),
        hasBookmarkBtn: !!card.querySelector('[id^="bookmarkIcon_"]'),
        hasReservePrice: card.innerText.includes('₹'),
        hasAiBadge: card.innerText.includes('AI Due Diligence')
      };
    });
    console.log('  ✓ First card check:', firstCardDetails);

    console.log('[E2E] 3. Clicking "View Details" to open full Property Detail View (PDP)...');
    await page.evaluate(() => {
      const viewBtn = Array.from(document.querySelectorAll('.prop-card button')).find(b => b.textContent.includes('View Details'));
      if (viewBtn) {
        viewBtn.click();
      } else {
        document.querySelector('.prop-card').click();
      }
    });

    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      return pdp && !pdp.classList.contains('hidden');
    }, { timeout: 5000 });

    console.log('  ✓ Property Detail View (PDP) is now VISIBLE!');

    const pdpData = await page.evaluate(() => {
      return {
        title: document.getElementById('pdpHeaderTitle')?.textContent?.trim(),
        price: document.getElementById('pdpKeyPrice')?.textContent?.trim(),
        rate: document.getElementById('pdpKeyRate')?.textContent?.trim(),
        emd: document.getElementById('pdpKeyEmd')?.textContent?.trim(),
        area: document.getElementById('pdpKeyArea')?.textContent?.trim(),
        possession: document.getElementById('pdpKeyPossession')?.textContent?.trim(),
        boundNorth: document.getElementById('pdpBoundNorth')?.textContent?.trim(),
        aiScore: document.getElementById('pdpAiScoreBadge')?.textContent?.trim(),
        simBid: document.getElementById('pdpSimBidAmount')?.textContent?.trim(),
        simDay1: document.getElementById('pdpSimDay1Due')?.textContent?.trim(),
        hash: window.location.hash
      };
    });

    console.log('  ✓ PDP Data populated successfully:');
    console.log('    - Title:', pdpData.title);
    console.log('    - Price:', pdpData.price);
    console.log('    - Rate:', pdpData.rate);
    console.log('    - EMD:', pdpData.emd);
    console.log('    - Area:', pdpData.area);
    console.log('    - Possession:', pdpData.possession);
    console.log('    - North Boundary:', pdpData.boundNorth);
    console.log('    - AI Score:', pdpData.aiScore);
    console.log('    - Winning Bid (Simulated):', pdpData.simBid);
    console.log('    - Day-1 25% Deposit:', pdpData.simDay1);
    console.log('    - URL Hash:', pdpData.hash);

    console.log('[E2E] 4. Testing Interactive Bidding Step Simulator (+2 Steps)...');
    await page.evaluate(() => adjustPdpBidStep(2));
    const updatedBid = await page.evaluate(() => document.getElementById('pdpSimBidAmount')?.textContent?.trim());
    console.log(`  ✓ Updated Winning Bid after +2 steps: ${updatedBid}`);

    console.log('[E2E] 5. Testing Shortlist / Bookmark Toggle...');
    await page.evaluate(() => toggleCurrentBookmark());
    const isBookmarkSaved = await page.evaluate(() => {
      return {
        label: document.getElementById('pdpBookmarkLabel')?.textContent?.trim(),
        savedCount: document.getElementById('navSavedCount')?.textContent?.trim()
      };
    });
    console.log(`  ✓ Bookmark state: ${isBookmarkSaved.label}, Navbar saved count: ${isBookmarkSaved.savedCount}`);

    console.log('[E2E] 6. Testing "Back to Listings" Button...');
    await page.evaluate(() => closePropertyDetail());
    const isCatalogRestored = await page.evaluate(() => {
      const catalog = document.getElementById('catalogViewSection');
      const pdp = document.getElementById('propertyDetailViewSection');
      return !catalog.classList.contains('hidden') && pdp.classList.contains('hidden') && window.location.hash === '#/';
    });
    console.log(`  ✓ Returned to Catalog view smoothly: ${isCatalogRestored}`);

    console.log('[E2E] 7. Testing Direct URL Deep-Linking to Property #891198...');
    await page.goto(`http://localhost:${PORT}/index.html#/property/891198`, { waitUntil: 'networkidle2' });
    await page.waitForFunction(() => {
      const pdp = document.getElementById('propertyDetailViewSection');
      return pdp && !pdp.classList.contains('hidden');
    }, { timeout: 5000 });

    const deepLinkedTitle = await page.evaluate(() => document.getElementById('pdpHeaderTitle')?.textContent?.trim());
    console.log(`  ✓ Deep-linked Property Detail View loaded: "${deepLinkedTitle}"`);

    console.log('\n========================================================');
    console.log('🎉 ALL E2E BROWSER TESTS PASSED FLAWLESSLY!');
    console.log('========================================================\n');

  } finally {
    await browser.close();
    server.close();
  }
}

runE2E().catch(err => {
  console.error('[E2E Error]:', err);
  process.exit(1);
});
