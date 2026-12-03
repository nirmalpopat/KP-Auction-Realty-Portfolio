const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');

const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const ARTIFACTS_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\dc6f9fe4-1365-4d38-95ce-16c1bd9e374d';

async function run() {
  console.log('Launching browser...');
  const browser = await puppeteer.launch({
    executablePath: CHROME_PATH,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1400,900']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 900 });

  page.on('console', msg => console.log('PAGE LOG:', msg.text()));
  page.on('pageerror', err => console.log('PAGE ERROR:', err.message));

  console.log('Navigating to http://localhost:8001/ ...');
  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
  await page.waitForSelector('.prop-card', { timeout: 10000 });

  console.log('Cards rendered!');
  const totalCards = await page.$$eval('.prop-card', cards => cards.length);
  console.log('Total cards in DOM:', totalCards);

  // Check Property #883001
  await page.evaluate(() => {
    if (typeof scrollToProperty === 'function') scrollToProperty('883001');
  });
  await new Promise(r => setTimeout(r, 1200));

  const card883001 = await page.$('#prop-card-883001');
  if (card883001) {
    console.log('Found #prop-card-883001!');
    const info = await page.evaluate(() => {
      const card = document.getElementById('prop-card-883001');
      const hero = card.querySelector('#heroImg_883001');
      const thumbs = Array.from(card.querySelectorAll('button img')).map(img => ({
        src: img.src,
        naturalWidth: img.naturalWidth,
        complete: img.complete
      }));
      return {
        heroSrc: hero ? hero.src : null,
        heroNaturalWidth: hero ? hero.naturalWidth : 0,
        thumbs,
        hasKpLogo: Array.from(card.querySelectorAll('img')).some(img => (img.src || '').includes('kp_logo.png'))
      };
    });
    console.log('Card #883001 Info:', JSON.stringify(info, null, 2));

    await card883001.screenshot({ path: path.join(ARTIFACTS_DIR, 'qa_verified_final_883001.png') });
    console.log('Saved Card #883001 screenshot to qa_verified_final_883001.png');
  }

  await browser.close();
  console.log('Done!');
}

run().catch(err => {
  console.error('Test error:', err);
  process.exit(1);
});
