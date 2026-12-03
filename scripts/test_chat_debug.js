const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

async function testChatDebug() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  
  page.on('console', msg => console.log('PAGE CONSOLE:', msg.text()));
  page.on('pageerror', err => console.log('PAGE ERROR:', err.toString()));

  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });

  const winBefore = await page.evaluate(() => {
    const el = document.getElementById('aiChatWindow');
    const btn = document.getElementById('aiChatToggleBtn');
    return {
      elFound: !!el,
      elClass: el ? el.className : null,
      btnFound: !!btn,
      btnRect: btn ? btn.getBoundingClientRect() : null,
      isChatOpen: window.isChatOpen
    };
  });
  console.log('Before click:', winBefore);

  // Trigger toggleAiChat directly via evaluate
  await page.evaluate(() => {
    console.log('Calling toggleAiChat()...');
    toggleAiChat();
  });

  const winAfterCall = await page.evaluate(() => {
    const el = document.getElementById('aiChatWindow');
    return {
      elClass: el ? el.className : null,
      isHidden: el ? el.classList.contains('hidden') : null,
      isFlex: el ? el.classList.contains('flex') : null,
      messagesCount: document.querySelectorAll('#aiChatMessages > div').length
    };
  });
  console.log('After toggleAiChat():', winAfterCall);

  // Now trigger click on the button
  await page.evaluate(() => {
    console.log('Clicking aiChatToggleBtn directly in DOM...');
    document.getElementById('aiChatToggleBtn').click();
  });

  const winAfterClick = await page.evaluate(() => {
    const el = document.getElementById('aiChatWindow');
    return {
      elClass: el ? el.className : null,
      isHidden: el ? el.classList.contains('hidden') : null,
      isFlex: el ? el.classList.contains('flex') : null
    };
  });
  console.log('After button click in DOM:', winAfterClick);

  // Now test puppeteer click
  const btn = await page.$('#aiChatToggleBtn');
  console.log('Puppeteer clicking #aiChatToggleBtn...');
  await btn.click();
  const winAfterPuppeteerClick = await page.evaluate(() => {
    const el = document.getElementById('aiChatWindow');
    return {
      elClass: el ? el.className : null,
      isHidden: el ? el.classList.contains('hidden') : null
    };
  });
  console.log('After Puppeteer click:', winAfterPuppeteerClick);

  await browser.close();
}

testChatDebug().catch(console.error);
