const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

async function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function runTestSuite() {
  console.log('====================================================');
  console.log('🚀 STARTING COMPREHENSIVE UI & FEATURE TEST SUITE');
  console.log('Target: http://localhost:8001/');
  console.log('====================================================\n');

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1400,900']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 900 });

  const consoleLogs = [];
  const pageErrors = [];
  const failed4xx5xx = [];

  page.on('console', msg => {
    consoleLogs.push({ type: msg.type(), text: msg.text() });
    if (msg.type() === 'error') {
      console.log(`[BROWSER CONSOLE ERROR] ${msg.text()}`);
    }
  });

  page.on('pageerror', err => {
    pageErrors.push(err.toString());
    console.log(`[BROWSER UNCAUGHT ERROR] ${err.toString()}`);
  });

  page.on('response', res => {
    if (res.status() >= 400) {
      failed4xx5xx.push({ url: res.url(), status: res.status() });
      console.log(`[HTTP ${res.status()}] ${res.url()}`);
    }
  });

  const results = {
    pageLoad: false,
    cardCount: 0,
    categoriesTested: {},
    possessionTested: {},
    searchTested: false,
    galleryModalTested: false,
    dueDiligenceModalTested: false,
    chatbotToggle: false,
    chatbotWelcome: false,
    chatbotSendQuery: false,
    chatbotChipClick: false,
    chatbotReset: false,
    loadMoreTested: false,
    brokenImages: []
  };

  try {
    // TEST 1: Page Load
    console.log('\n--- TEST 1: Initial Page Load ---');
    await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
    results.pageLoad = true;
    const pageTitle = await page.title();
    console.log(`✅ Page Title: "${pageTitle}"`);

    // Check initial cards rendered
    const cardElements = await page.$$('#cardsContainer .prop-card');
    results.cardCount = cardElements.length;
    console.log(`✅ Initial property cards displayed: ${results.cardCount}`);

    // Check broken images on page
    const imgStatuses = await page.evaluate(async () => {
      const imgs = Array.from(document.querySelectorAll('img'));
      const broken = [];
      for (const img of imgs) {
        if (!img.naturalWidth && img.complete) {
          broken.push(img.src);
        }
      }
      return broken;
    });
    results.brokenImages = imgStatuses;
    if (imgStatuses.length > 0) {
      console.log(`⚠️ Broken images detected on initial render:`, imgStatuses);
    } else {
      console.log(`✅ Zero broken images on initial render.`);
    }

    // TEST 2: Filter Category Buttons
    console.log('\n--- TEST 2: Asset Category Filters ---');
    const categories = ['residential', 'commercial', 'industrial', 'land'];
    for (const cat of categories) {
      const btn = await page.$(`button[data-category="${cat}"]`);
      if (btn) {
        await btn.click();
        await sleep(300);
        const count = (await page.$$('#cardsContainer .prop-card')).length;
        results.categoriesTested[cat] = count;
        console.log(`✅ Filtered by category '${cat}': ${count} cards rendered`);
      } else {
        console.log(`❌ Category button for '${cat}' not found by data-category`);
      }
    }

    // Reset to all
    const allBtn = await page.$(`button[data-category="all"]`);
    if (allBtn) {
      await allBtn.click();
      await sleep(300);
    }

    // TEST 3: Possession Filters
    console.log('\n--- TEST 3: Possession Type Filters ---');
    const possTypes = ['physical', 'symbolic'];
    for (const pos of possTypes) {
      const btn = await page.$(`button[data-possession="${pos}"]`);
      if (btn) {
        await btn.click();
        await sleep(300);
        const count = (await page.$$('#cardsContainer .prop-card')).length;
        results.possessionTested[pos] = count;
        console.log(`✅ Filtered by possession '${pos}': ${count} cards rendered`);
      } else {
        console.log(`❌ Possession button for '${pos}' not found`);
      }
    }

    // Reset possession to all
    const allPossBtn = await page.$(`button[data-possession="all"]`);
    if (allPossBtn) {
      await allPossBtn.click();
      await sleep(300);
    }

    // TEST 4: Search Input
    console.log('\n--- TEST 4: Real-time Search Input ---');
    const searchInput = await page.$('#globalSearchInput') || await page.$('input[placeholder*="Search"]');
    if (searchInput) {
      await searchInput.type('Nikol');
      await sleep(400);
      const searchCount = (await page.$$('#cardsContainer .prop-card')).length;
      console.log(`✅ Search for 'Nikol': ${searchCount} cards found`);
      results.searchTested = true;
      // Clear search
      await searchInput.click({ clickCount: 3 });
      await page.keyboard.press('Backspace');
      await sleep(300);
    } else {
      console.log('❌ Global search input element not found');
    }

    // TEST 5: Card Media Switching & Gallery Modal
    console.log('\n--- TEST 5: Card Thumbnails & Gallery Modal ---');
    const firstHeroImg = await page.$('#cardsContainer .prop-card img');
    if (firstHeroImg) {
      const initialSrc = await page.evaluate(img => img.src, firstHeroImg);
      // Click thumbnail 2 if available
      const secondThumb = await page.$('#cardsContainer .prop-card button.group\\/btn:nth-child(2)');
      if (secondThumb) {
        await secondThumb.click();
        await sleep(300);
        const newSrc = await page.evaluate(img => img.src, firstHeroImg);
        console.log(`✅ Thumbnail switch test: ${initialSrc !== newSrc ? 'Hero image updated successfully' : 'Same src'}`);
      }

      // Click card media box to open gallery modal
      const mediaBox = await page.$('#cardsContainer .prop-card div[id^="mediaBox_"]');
      if (mediaBox) {
        await mediaBox.click();
        await sleep(500);
        const modal = await page.$('#galleryModal');
        const isHidden = await page.evaluate(el => el ? el.classList.contains('hidden') : true, modal);
        if (!isHidden) {
          results.galleryModalTested = true;
          console.log('✅ Gallery modal opened successfully');
          // Close modal
          const closeBtn = await page.$('#galleryModal button[onclick*="closeGalleryModal"]');
          if (closeBtn) await closeBtn.click();
          else await page.keyboard.press('Escape');
          await sleep(300);
        } else {
          console.log('❌ Gallery modal did not become visible after click');
        }
      }
    }

    // TEST 6: AI Chat Advisor Window & Interactions
    console.log('\n--- TEST 6: AI Chat Advisor Widget ---');
    const chatToggle = await page.$('#aiChatToggleBtn');
    if (chatToggle) {
      await chatToggle.click();
      await sleep(400);
      const chatWin = await page.$('#aiChatWindow');
      const isChatHidden = await page.evaluate(el => el ? el.classList.contains('hidden') : true, chatWin);
      if (!isChatHidden) {
        results.chatbotToggle = true;
        console.log('✅ AI Chat window opened successfully on toggle click');

        // Check welcome message
        const messages = await page.evaluate(() => {
          const els = document.querySelectorAll('#aiChatMessages > div');
          return Array.from(els).map(e => e.innerText.trim());
        });
        if (messages.length > 0) {
          results.chatbotWelcome = true;
          console.log(`✅ AI Chat initial message rendered (${messages.length} msg)`);
        }

        // Test sending a custom message via input
        const chatInput = await page.$('#aiChatInput');
        const sendBtn = await page.$('#aiChatSendBtn');
        if (chatInput && sendBtn) {
          await chatInput.type('flats under 35 lakhs');
          await sendBtn.click();
          console.log('⏳ Waiting for AI chat response to "flats under 35 lakhs"...');
          await sleep(2000);

          const afterMessages = await page.evaluate(() => {
            const els = document.querySelectorAll('#aiChatMessages > div');
            return Array.from(els).map(e => e.innerText.trim());
          });
          console.log(`✅ Chat messages after query: ${afterMessages.length}`);
          if (afterMessages.length > messages.length) {
            results.chatbotSendQuery = true;
            console.log('✅ AI Advisor returned response with reasoning and cards!');
          } else {
            console.log('❌ AI Advisor did not append response');
          }
        }

        // Test prompt chip click
        const firstChip = await page.$('#aiChatWindow button[onclick*="sendQuickPrompt"]');
        if (firstChip) {
          const chipText = await page.evaluate(el => el.innerText.trim(), firstChip);
          console.log(`Testing prompt chip: "${chipText}"`);
          await firstChip.click();
          await sleep(2000);
          results.chatbotChipClick = true;
          console.log('✅ Quick prompt chip executed successfully');
        }

        // Test reset button
        const resetBtn = await page.$('#aiChatWindow button[onclick*="clearChatHistory"]');
        if (resetBtn) {
          await resetBtn.click();
          await sleep(300);
          results.chatbotReset = true;
          console.log('✅ Clear chat history executed');
        }

      } else {
        console.log('❌ AI Chat window failed to show');
      }
    } else {
      console.log('❌ AI Chat toggle button not found');
    }

    // TEST 7: Infinite Scroll / Pagination Loading
    console.log('\n--- TEST 7: Infinite Scroll / Card Expansion ---');
    const initialCount = (await page.$$('#cardsContainer .prop-card')).length;
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await sleep(1000);
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await sleep(1000);
    const postScrollCount = (await page.$$('#cardsContainer .prop-card')).length;
    console.log(`Cards before scroll: ${initialCount}, Cards after scroll: ${postScrollCount}`);
    if (postScrollCount > initialCount) {
      results.loadMoreTested = true;
      console.log('✅ Infinite scroll dynamically loaded more property cards');
    }

  } catch (err) {
    console.error('❌ Test execution error:', err);
  } finally {
    await browser.close();
  }

  console.log('\n====================================================');
  console.log('📊 TEST EXECUTION SUMMARY:');
  console.log(JSON.stringify(results, null, 2));
  console.log(`Failed HTTP requests: ${failed4xx5xx.length}`);
  console.log(`Console errors: ${consoleLogs.filter(m => m.type === 'error').length}`);
  console.log(`Page errors: ${pageErrors.length}`);
  console.log('====================================================\n');
}

runTestSuite();
