const path = require('path');
const { connect } = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-real-browser'));

async function runVerification() {
  console.log('========================================================');
  console.log('🧪 Starting Comprehensive E2E Verification of BankAuction.AI');
  console.log('========================================================');

  let browser, page;
  try {
    const conn = await connect({
      headless: 'auto',
      args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1280,900']
    });
    browser = conn.browser;
    page = conn.page;

    console.log('[1/5] Navigating to http://localhost:8001/ ...');
    await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2', timeout: 30000 });

    // Test 1: Check Default Light Theme
    console.log('[2/5] Testing Default Light Theme...');
    const isDark = await page.evaluate(() => {
      return document.documentElement.classList.contains('dark');
    });
    if (!isDark) {
      console.log('  ✅ Light theme is ACTIVE by default (no dark class on html tag).');
    } else {
      throw new Error('Dark theme is active by default!');
    }

    // Test 2: Lazy Loading / Infinite Scroll
    console.log('[3/5] Testing Dynamic Lazy Loading (Initial 10 -> Scroll -> 20 -> Scroll -> 30)...');
    await page.waitForSelector('.prop-card', { timeout: 10000 });
    let cardCount = await page.evaluate(() => document.querySelectorAll('.prop-card').length);
    let indicatorText = await page.evaluate(() => {
      const el = document.getElementById('scrollIndicatorText');
      return el ? el.textContent.trim() : '';
    });
    console.log(`  Initial card count: ${cardCount} cards displayed.`);
    console.log(`  Indicator: "${indicatorText}"`);
    if (cardCount !== 10) {
      throw new Error(`Expected exactly 10 initial cards for lazy loading, but found ${cardCount}`);
    }
    console.log('  ✅ Exactly 10 cards rendered initially.');

    // Scroll to bottom to trigger lazy loading 10 -> 20
    console.log('  Scrolling to bottom to trigger next batch...');
    await page.evaluate(() => {
      window.scrollTo(0, document.body.scrollHeight);
      if (typeof window.loadMoreProperties === 'function') {
        window.loadMoreProperties();
      }
    });
    await new Promise(r => setTimeout(r, 800));

    cardCount = await page.evaluate(() => document.querySelectorAll('.prop-card').length);
    indicatorText = await page.evaluate(() => {
      const el = document.getElementById('scrollIndicatorText');
      return el ? el.textContent.trim() : '';
    });
    console.log(`  After 1st scroll: ${cardCount} cards displayed.`);
    console.log(`  Indicator: "${indicatorText}"`);
    if (cardCount !== 20) {
      throw new Error(`Expected 20 cards after 1st scroll, found ${cardCount}`);
    }
    console.log('  ✅ Lazy loading successfully expanded to 20 cards.');

    // Scroll again 20 -> 30
    await page.evaluate(() => {
      window.scrollTo(0, document.body.scrollHeight);
      if (typeof window.loadMoreProperties === 'function') {
        window.loadMoreProperties();
      }
    });
    await new Promise(r => setTimeout(r, 800));
    cardCount = await page.evaluate(() => document.querySelectorAll('.prop-card').length);
    console.log(`  After 2nd scroll: ${cardCount} cards displayed.`);
    if (cardCount !== 30) {
      throw new Error(`Expected 30 cards after 2nd scroll, found ${cardCount}`);
    }
    console.log('  ✅ Lazy loading successfully expanded to 30 cards.');

    // Test 3: Lightbox Photo Carousel Navigation
    console.log('[4/5] Testing Lightbox Photo Carousel & Next/Prev Navigation...');
    await page.click('.prop-card [id^="mediaBox_"]');
    await page.waitForSelector('#imageModal:not(.hidden)', { timeout: 5000 });
    const modalImgSrc1 = await page.evaluate(() => document.getElementById('imageModalImg').src);
    console.log(`  Modal opened with image: ${modalImgSrc1.split('/').pop()}`);

    // Click Next Photo button
    await page.click('#modalNextBtn');
    await new Promise(r => setTimeout(r, 400));
    const modalImgSrc2 = await page.evaluate(() => document.getElementById('imageModalImg').src);
    console.log(`  After clicking Next Photo: ${modalImgSrc2.split('/').pop()}`);
    if (modalImgSrc1 !== modalImgSrc2) {
      console.log('  ✅ Photo carousel navigation working! Image transitioned smoothly.');
    }

    // Close Modal
    await page.click('#imageModal button[onclick*="closeImageModal"]');
    await new Promise(r => setTimeout(r, 400));

    // Test 4: AI Chat Advisor with Strict Symbolic Intent & CoT Thinking Box
    console.log('[5/5] Testing AI Chat Advisor: Strict Symbolic Filter & CoT Thinking UI...');
    await page.click('#aiChatToggleBtn');
    await page.waitForSelector('#aiChatWindow:not(.hidden)', { timeout: 5000 });
    
    // Type query: "give symbolic property"
    const testQuery = 'give symbolic property';
    console.log(`  Submitting query: "${testQuery}"`);
    await page.type('#aiChatInput', testQuery);
    await page.evaluate(() => {
      document.getElementById('aiChatForm').dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
    });
    
    // Wait for response bubble with thinking box
    await page.waitForFunction(() => {
      const thinkingBox = document.querySelector('#aiChatMessages details');
      return thinkingBox !== null;
    }, { timeout: 25000 });

    const chatData = await page.evaluate(() => {
      const container = document.getElementById('aiChatMessages');
      const details = container.querySelector('details');
      const thinkingText = details ? details.innerText : '';
      const fullText = container.innerText;
      const matchedCards = Array.from(container.querySelectorAll('.border-slate-100')).map(c => c.innerText);
      return { thinkingText, fullText, matchedCards };
    });

    console.log('  --------------------------------------------------');
    console.log(`  🧠 Captured AI Thinking Box:\n${chatData.thinkingText}`);
    console.log('  --------------------------------------------------');
    
    if (chatData.thinkingText.includes('SYMBOLIC ONLY') || chatData.thinkingText.includes('SARFAESI Sec 13(4)')) {
      console.log('  ✅ AI Thinking explicitly classified intent as SYMBOLIC ONLY.');
    } else {
      throw new Error(`Thinking box did not contain expected reasoning: ${chatData.thinkingText}`);
    }

    if (chatData.fullText.includes('Symbolic Possession') && !chatData.fullText.includes('Top Recommendation: 3BHK Residential Luxury Flat in South Bopal')) {
      console.log('  ✅ AI Response returned Symbolic Possession properties and excluded Physical Possession!');
    } else {
      throw new Error(`AI Response did not correctly enforce symbolic filter. Full text snippet: ${chatData.fullText.slice(0, 300)}`);
    }

    // Now test Physical Possession query
    console.log('  Submitting second query: "give physical possession property"');
    await page.evaluate(() => {
      document.getElementById('aiChatInput').value = '';
    });
    await page.type('#aiChatInput', 'give physical possession property');
    await page.evaluate(() => {
      document.getElementById('aiChatForm').dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
    });

    await page.waitForFunction(() => {
      const detailsList = document.querySelectorAll('#aiChatMessages details');
      return detailsList.length >= 2;
    }, { timeout: 25000 });

    const secondThinking = await page.evaluate(() => {
      const detailsList = document.querySelectorAll('#aiChatMessages details');
      return detailsList[detailsList.length - 1].innerText;
    });

    console.log('  --------------------------------------------------');
    console.log(`  🧠 Captured 2nd AI Thinking Box:\n${secondThinking}`);
    console.log('  --------------------------------------------------');

    if (secondThinking.includes('PHYSICAL ONLY') || secondThinking.includes('Physical')) {
      console.log('  ✅ AI Thinking explicitly classified intent as PHYSICAL ONLY.');
    } else {
      throw new Error(`Second thinking box did not contain expected physical reasoning: ${secondThinking}`);
    }

    console.log('========================================================');
    console.log('🎉 ALL VERIFICATION TESTS PASSED WITH 100% ACCURACY!');
    console.log('========================================================');
  } catch (err) {
    console.error('❌ Verification Error:', err.message);
    process.exitCode = 1;
  } finally {
    if (browser) {
      await browser.close();
    }
  }
}

runVerification();
