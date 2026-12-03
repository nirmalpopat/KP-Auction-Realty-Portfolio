const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

const ARTIFACT_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\dc6f9fe4-1365-4d38-95ce-16c1bd9e374d';

function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

async function runVisualQA() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });

  console.log('1. Loading http://localhost:8001/ ...');
  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
  await sleep(500);

  // Screenshot 1: Initial Landing Page
  const shot1 = path.join(ARTIFACT_DIR, 'qa_1_landing.png');
  await page.screenshot({ path: shot1 });
  console.log('Saved screenshot 1:', shot1);

  // Inspect initial 10 cards on screen
  const initialCards = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('#cardsContainer .prop-card')).map((c, idx) => {
      const id = c.querySelector('a[href]')?.innerText.trim();
      const title = c.querySelector('h3')?.innerText.trim();
      const price = c.querySelector('.text-2xl')?.innerText.trim();
      const img = c.querySelector('img')?.getAttribute('src');
      return { idx, id, title, price, img };
    });
  });
  console.log('\n--- Initial 10 Cards Rendered on Landing Page ---');
  initialCards.forEach(c => console.log(`  [${c.idx}] ${c.id} | ${c.price} | ${c.title} | img=${c.img}`));

  // Scroll down to cards row 1 & 2 and take screenshot showing the duplicate Viaan Business Hub cards
  await page.evaluate(() => window.scrollBy(0, 500));
  await sleep(300);
  const shot2 = path.join(ARTIFACT_DIR, 'qa_2_duplicate_cards.png');
  await page.screenshot({ path: shot2 });
  console.log('Saved screenshot 2 (Duplicate cards view):', shot2);

  // Test Dark Mode visual bug!
  console.log('\n--- Testing Dark Mode Visuals ---');
  await page.evaluate(() => toggleTheme());
  await sleep(300);
  const shot3 = path.join(ARTIFACT_DIR, 'qa_3_dark_mode.png');
  await page.screenshot({ path: shot3 });
  console.log('Saved screenshot 3 (Dark mode):', shot3);

  // Check contrast issues in dark mode
  const darkCheck = await page.evaluate(() => {
    const card = document.querySelector('.prop-card');
    const title = card?.querySelector('h3');
    const price = card?.querySelector('.text-2xl');
    return {
      cardBg: card ? window.getComputedStyle(card).backgroundColor : null,
      titleColor: title ? window.getComputedStyle(title).color : null,
      priceColor: price ? window.getComputedStyle(price).color : null
    };
  });
  console.log('Dark Mode Card Computed Styles:', darkCheck);

  // Switch back to light mode
  await page.evaluate(() => toggleTheme());
  await sleep(200);

  // Test Chatbot "View Card" overlap on desktop when target card is in 3rd column!
  console.log('\n--- Testing Chatbot "View Card" Desktop Overlap ---');
  await page.click('#aiChatToggleBtn');
  await sleep(400);
  await page.type('#aiChatInput', 'symbloic');
  await page.click('#aiChatSendBtn');
  await page.waitForFunction(() => {
    const msgs = document.querySelectorAll('#aiChatMessages > div');
    return msgs.length >= 3 && !document.getElementById('typingIndicator');
  }, { timeout: 10000 }).catch(() => {});
  await sleep(800);

  // Click View Card on first result
  await page.evaluate(() => {
    const btn = document.querySelector('#aiChatMessages button[onclick*="scrollToProperty"]');
    if (btn) btn.click();
  });
  await sleep(1000);

  const shot4 = path.join(ARTIFACT_DIR, 'qa_4_chat_view_card.png');
  await page.screenshot({ path: shot4 });
  console.log('Saved screenshot 4 (After clicking View Card in Chat):', shot4);

  // Check if chat window overlaps with the highlighted card!
  const overlapInfo = await page.evaluate(() => {
    const chatWin = document.getElementById('aiChatWindow');
    const highlighted = document.querySelector('.prop-card.ring-4');
    if (!chatWin || !highlighted) return { foundHighlighted: !!highlighted };
    const cr = chatWin.getBoundingClientRect();
    const hr = highlighted.getBoundingClientRect();
    const overlapsHorizontally = !(cr.right < hr.left || cr.left > hr.right);
    const overlapsVertically = !(cr.bottom < hr.top || cr.top > hr.bottom);
    return {
      foundHighlighted: true,
      chatRect: { left: Math.round(cr.left), top: Math.round(cr.top), right: Math.round(cr.right), bottom: Math.round(cr.bottom) },
      cardRect: { left: Math.round(hr.left), top: Math.round(hr.top), right: Math.round(hr.right), bottom: Math.round(hr.bottom) },
      isCoveredByChatWindow: overlapsHorizontally && overlapsVertically
    };
  });
  console.log('Chat Window vs Highlighted Card Overlap Check:', overlapInfo);

  await browser.close();
}

runVisualQA().catch(console.error);
