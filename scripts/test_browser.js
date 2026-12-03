const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

async function testHeadless() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  
  const consoleMessages = [];
  const pageErrors = [];
  const failedRequests = [];

  page.on('console', msg => consoleMessages.push({ type: msg.type(), text: msg.text() }));
  page.on('pageerror', err => pageErrors.push(err.toString()));
  page.on('requestfailed', req => failedRequests.push({ url: req.url(), failure: req.failure() }));
  page.on('response', res => {
    if (res.status() >= 400) {
      failedRequests.push({ url: res.url(), status: res.status() });
    }
  });

  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
  const title = await page.title();
  
  console.log('Page Title:', title);
  console.log('Failed Requests / 4xx / 5xx:', failedRequests);
  console.log('Console Errors:', consoleMessages.filter(m => m.type === 'error'));
  console.log('Page Errors:', pageErrors);

  await browser.close();
}

testHeadless().catch(console.error);
