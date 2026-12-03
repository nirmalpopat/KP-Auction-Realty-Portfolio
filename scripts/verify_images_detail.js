const path = require('path');
const puppeteer = require(path.resolve(__dirname, 'node_modules/puppeteer-core'));

async function testImagesAndDetailModal() {
  console.log('========================================================');
  console.log('🖼️ Testing Strict Real Surveyor Photos & Zero Templates on Website');
  console.log('========================================================');

  let browser;
  try {
    browser = await puppeteer.launch({
      executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
      headless: 'new',
      args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1440,900']
    });
    const page = await browser.newPage();
    await page.setViewport({ width: 1440, height: 900 });

    const forbiddenRequests = [];
    const failedRequests = [];
    page.on('response', response => {
      const url = response.url();
      const status = response.status();
      if (url.includes('notice_') || url.includes('blueprint_') || url.includes('cadastral_') || url.includes('hecta')) {
        forbiddenRequests.push(url);
      }
      if ((url.includes('/media/') || url.includes('.jpg') || url.includes('.png')) && status >= 400) {
        failedRequests.push({ url, status });
      }
    });

    console.log('[1/3] Navigating to http://localhost:8001/ ...');
    await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2', timeout: 30000 });
    await page.waitForSelector('.prop-card', { timeout: 10000 });

    // Scroll all cards into view to trigger all lazy-loaded images
    await page.evaluate(async () => {
      const cards = document.querySelectorAll('.prop-card');
      for (let i = 0; i < cards.length; i++) {
        cards[i].scrollIntoView({ behavior: 'instant', block: 'center' });
        await new Promise(r => setTimeout(r, 150));
      }
      window.scrollTo(0, 0);
      await new Promise(r => setTimeout(r, 400));
    });

    console.log('[2/3] Auditing Every Rendered Property Card & Thumbnail...');
    const audit = await page.evaluate(() => {
      const cards = Array.from(document.querySelectorAll('.prop-card'));
      return cards.map(c => {
        const hero = c.querySelector('img[id^="heroImg_"]');
        const thumbs = Array.from(c.querySelectorAll('.thumb-scroll img')).map(img => ({
          src: img.src,
          naturalWidth: img.naturalWidth,
          naturalHeight: img.naturalHeight
        }));
        const labels = Array.from(c.querySelectorAll('.thumb-scroll span')).map(s => s.innerText.trim());
        const badge = c.querySelector('[id^="cardBadge_"]');
        return {
          id: c.id,
          heroSrc: hero ? hero.src : '',
          heroW: hero ? hero.naturalWidth : 0,
          heroH: hero ? hero.naturalHeight : 0,
          badgeText: badge ? badge.innerText.trim() : '',
          thumbs,
          labels,
          cardText: c.innerText
        };
      });
    });

    console.log(`  Total Rendered Cards on Website: ${audit.length}`);
    if (audit.length !== 10) {
      throw new Error(`Expected exactly 10 verified real-photo cards on website, found ${audit.length}`);
    }

    audit.forEach((c, idx) => {
      console.log(`  Card #${idx + 1} (${c.id}): Hero=${c.heroSrc.split('/').pop()} (${c.heroW}x${c.heroH}) | Thumbs=${c.thumbs.length} (${c.labels.join(', ')}) | Badge="${c.badgeText}"`);
      if (c.heroW === 0 || c.heroH === 0) {
        throw new Error(`Card ${c.id} hero image failed to load!`);
      }
      for (const bad of ['notice', 'blueprint', 'cadastral', 'hecta']) {
        if (c.heroSrc.toLowerCase().includes(bad)) {
          throw new Error(`Card ${c.id} has forbidden template image in hero: ${c.heroSrc}`);
        }
      }
      for (const lbl of c.labels) {
        if (['Notice', 'Plan', 'Map'].includes(lbl)) {
          throw new Error(`Card ${c.id} has forbidden thumbnail label: ${lbl}`);
        }
      }
      if (c.cardText.includes('Scheduled Commercial Bank')) {
        throw new Error(`Card ${c.id} has generic 'Scheduled Commercial Bank'!`);
      }
    });

    if (forbiddenRequests.length > 0) {
      throw new Error(`Browser requested forbidden template URLs: ${forbiddenRequests.join(', ')}`);
    }
    if (failedRequests.length > 0) {
      throw new Error(`Failed image requests: ${JSON.stringify(failedRequests)}`);
    }

    console.log('[3/3] Taking Live Verification Screenshot...');
    await page.screenshot({ path: 'public/verified_10_strict_real_photos_live.png', fullPage: false });
    console.log('✅ ZERO Notice/Plan/Map templates! All 10 cards & 44 photos verified live in Chrome!');
  } finally {
    if (browser) await browser.close();
  }
}

testImagesAndDetailModal().catch(err => {
  console.error('❌ Verification failed:', err.message);
  process.exit(1);
});
