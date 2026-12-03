const path = require('path');
const fs = require('fs');
const { connect } = require('../backend/node_modules/puppeteer-real-browser');

const PROFILE_DIR = path.join(__dirname, '../.chrome_profile_crawler');

// Anti-bot randomized jitter delay function
const humanDelay = (minMs = 1800, maxMs = 3800) =>
  new Promise(r => setTimeout(r, minMs + Math.random() * (maxMs - minMs)));

async function waitTurnstileSolved(page, label = '') {
  for (let i = 0; i < 25; i++) {
    await new Promise(r => setTimeout(r, 1000));
    try {
      const status = await page.evaluate(() => {
        const text = document.body ? document.body.innerText : '';
        const isChallenge = text.includes('Verifying you are human') ||
                            text.includes('Performing security verification') ||
                            text.includes('Just a moment');
        return { isChallenge, title: document.title, len: text.length };
      });
      if (!status.isChallenge && status.len > 300) {
        console.log(`  [${label}] Challenge passed at ${i + 1}s! Title: "${status.title}"`);
        return true;
      }
    } catch (e) {}
  }
  console.log(`  [${label}] Timed out waiting for Turnstile.`);
  return false;
}

async function run() {
  const conn = await connect({
    headless: false,
    turnstile: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      `--user-data-dir=${PROFILE_DIR}`,
      '--window-size=1280,800'
    ]
  });

  const { browser, page } = conn;

  try {
    // 1. Test eAuctionsIndia with full Turnstile wait
    console.log('=== 1. Testing eAuctionsIndia Detail Page with Turnstile Solver ===');
    for (const aid of ['899986', '899988', '903509']) {
      await humanDelay(2000, 4200);
      await page.goto(`https://www.eauctionsindia.com/properties/${aid}`, { waitUntil: 'domcontentloaded', timeout: 45000 });
      const solved = await waitTurnstileSolved(page, `eAuction #${aid}`);
      if (solved) {
        await new Promise(r => setTimeout(r, 1500));
        const info = await page.evaluate((id) => {
          const text = document.body.innerText;
          const imgs = Array.from(document.querySelectorAll('img')).map(i => i.src).filter(s => !s.includes('logo') && !s.includes('favicon'));
          return { id, title: document.title, snippet: text.replace(/\s+/g, ' ').slice(0, 600), imgs };
        }, aid);
        console.log(`  eAuction #${aid} Extracted:`, JSON.stringify(info, null, 2));
      }
    }

    // 2. Test Baanknet Ahmedabad Search & API Interception
    console.log('\n=== 2. Testing Baanknet (PSB Alliance) Ahmedabad Search ===');
    const apiResponses = [];
    page.on('response', async (resp) => {
      const url = resp.url();
      const ct = (resp.headers()['content-type'] || '').toLowerCase();
      if (ct.includes('json') && !url.includes('google') && !url.includes('twitter')) {
        try {
          const data = await resp.json();
          apiResponses.push({ url, dataPreview: JSON.stringify(data).slice(0, 1200), fullData: data });
        } catch (e) {}
      }
    });

    await page.goto('https://baanknet.com', { waitUntil: 'domcontentloaded', timeout: 45000 });
    await new Promise(r => setTimeout(r, 4000));

    // Find input box on baanknet home page and search for Ahmedabad
    const searchTriggered = await page.evaluate(async () => {
      const inputs = Array.from(document.querySelectorAll('input'));
      const searchInput = inputs.find(i => (i.placeholder || '').toLowerCase().includes('city') || (i.placeholder || '').toLowerCase().includes('search') || (i.placeholder || '').toLowerCase().includes('location') || i.type === 'text');
      if (searchInput) {
        searchInput.focus();
        searchInput.value = 'Ahmedabad';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        searchInput.dispatchEvent(new Event('change', { bubbles: true }));
        return { found: true, placeholder: searchInput.placeholder };
      }
      return { found: false, inputs: inputs.map(i => ({ type: i.type, placeholder: i.placeholder, id: i.id })) };
    });
    console.log('  Baanknet Search Input:', searchTriggered);
    await new Promise(r => setTimeout(r, 4000));

    // Click any dropdown suggestion for Ahmedabad or search button
    await page.evaluate(() => {
      const items = Array.from(document.querySelectorAll('li, div, span, button, a'));
      const ahm = items.find(el => (el.innerText || '').trim().toLowerCase() === 'ahmedabad' || (el.innerText || '').trim().toLowerCase().includes('ahmedabad, gujarat'));
      if (ahm) ahm.click();
      const searchBtn = items.find(el => (el.innerText || '').trim().toLowerCase() === 'search');
      if (searchBtn) searchBtn.click();
    });

    await new Promise(r => setTimeout(r, 6000));

    console.log(`  Captured ${apiResponses.length} JSON API calls from Baanknet:`);
    for (const r of apiResponses) {
      console.log(`    - URL: ${r.url}`);
      console.log(`      Preview: ${r.dataPreview.slice(0, 250)}...`);
    }

    fs.writeFileSync(
      path.join(__dirname, '../data/baanknet_ahmedabad_api_dump.json'),
      JSON.stringify(apiResponses.map(r => ({ url: r.url, dataPreview: r.dataPreview })), null, 2),
      'utf-8'
    );
  } catch (e) {
    console.error('Error:', e);
  } finally {
    try { await browser.close(); } catch (e) {}
  }
}

run();
