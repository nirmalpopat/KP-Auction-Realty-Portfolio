const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

async function inspectPageLoad() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  
  page.on('console', msg => console.log(`[CONSOLE ${msg.type().toUpperCase()}] ${msg.text()}`));
  page.on('pageerror', err => console.log(`[PAGE ERROR] ${err.stack || err.toString()}`));

  console.log('Navigating to http://localhost:8001/ ...');
  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle0' });

  console.log('\nChecking functions on window:');
  const funcs = await page.evaluate(() => {
    return {
      toggleAiChat: typeof window.toggleAiChat,
      initAiChat: typeof window.initAiChat,
      renderCards: typeof window.renderCards,
      applyFiltersAndSort: typeof window.applyFiltersAndSort,
      openGalleryModal: typeof window.openGalleryModal,
      isChatOpen: typeof window.isChatOpen
    };
  });
  console.log(funcs);

  await browser.close();
}

inspectPageLoad().catch(console.error);
