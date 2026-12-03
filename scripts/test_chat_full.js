const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

async function testChatFull() {
  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  const page = await browser.newPage();
  
  page.on('console', msg => console.log(`[PAGE CONSOLE ${msg.type()}]:`, msg.text()));
  page.on('pageerror', err => console.log('[PAGE ERROR]:', err.toString()));

  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });

  // 1. Click toggle button
  console.log('Clicking #aiChatToggleBtn...');
  await page.click('#aiChatToggleBtn');
  await new Promise(r => setTimeout(r, 500));

  // 2. Check if chat window is visible
  const state1 = await page.evaluate(() => {
    const win = document.getElementById('aiChatWindow');
    return {
      classList: Array.from(win.classList),
      display: window.getComputedStyle(win).display,
      messages: Array.from(document.querySelectorAll('#aiChatMessages > div')).map(e => e.innerText.trim())
    };
  });
  console.log('Chat window after toggle:', state1);

  // 3. Test sending a message
  console.log('\nTyping query into #aiChatInput: "properties in paldi"...');
  await page.type('#aiChatInput', 'properties in paldi');
  await page.click('#aiChatSendBtn');
  
  console.log('Waiting for response (up to 6s)...');
  await page.waitForSelector('#aiChatMessages details', { timeout: 7000 }).catch(() => console.log('Details not found within 7s'));
  await new Promise(r => setTimeout(r, 1000));

  const state2 = await page.evaluate(() => {
    const msgs = Array.from(document.querySelectorAll('#aiChatMessages > div')).map(e => e.innerText.trim());
    const cards = Array.from(document.querySelectorAll('#aiChatMessages .truncate')).map(e => e.innerText.trim());
    return {
      messagesCount: msgs.length,
      lastMessageSnippet: msgs[msgs.length - 1]?.slice(0, 300),
      cardsFound: cards
    };
  });
  console.log('Chat state after query:', state2);

  // 4. Test clicking one of the suggested followup buttons
  const followups = await page.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('#aiChatFollowups button'));
    return btns.map(b => b.innerText.trim());
  });
  console.log('\nFollowup buttons available:', followups);

  if (followups.length > 0) {
    console.log('Clicking followup button:', followups[0]);
    await page.evaluate(() => {
      document.querySelector('#aiChatFollowups button').click();
    });
    await new Promise(r => setTimeout(r, 2000));

    const state3 = await page.evaluate(() => {
      const msgs = Array.from(document.querySelectorAll('#aiChatMessages > div')).map(e => e.innerText.trim());
      return {
        messagesCount: msgs.length,
        lastMessageSnippet: msgs[msgs.length - 1]?.slice(0, 200)
      };
    });
    console.log('Chat state after clicking followup:', state3);
  }

  // 5. Test greeting "hello"
  console.log('\nTesting greeting "hello"...');
  await page.type('#aiChatInput', 'hello');
  await page.click('#aiChatSendBtn');
  await new Promise(r => setTimeout(r, 1500));

  const stateHello = await page.evaluate(() => {
    const msgs = Array.from(document.querySelectorAll('#aiChatMessages > div')).map(e => e.innerText.trim());
    return msgs[msgs.length - 1];
  });
  console.log('Response to "hello":\n', stateHello);

  await browser.close();
}

testChatFull().catch(console.error);
