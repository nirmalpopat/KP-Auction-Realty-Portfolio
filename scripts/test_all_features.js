const path = require('path');
const puppeteer = require(path.join(__dirname, '..', 'backend', 'node_modules', 'puppeteer-core'));

function sleep(ms) {
  return new Promise(r => setTimeout(r, ms));
}

async function runComprehensiveAudit() {
  console.log('===============================================================');
  console.log('🔍 BANKAUCTION.AI - COMPREHENSIVE AUTOMATED FEATURE AUDIT');
  console.log('Target: http://localhost:8001/');
  console.log('===============================================================\n');

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 900 });

  const consoleErrors = [];
  const uncaughtExceptions = [];
  const network4xx5xx = [];

  page.on('console', msg => {
    if (msg.type() === 'error') {
      consoleErrors.push(msg.text());
    }
  });

  page.on('pageerror', err => uncaughtExceptions.push(err.toString()));

  page.on('response', res => {
    if (res.status() >= 400) {
      network4xx5xx.push({ url: res.url(), status: res.status() });
    }
  });

  const findings = [];

  // 1. Initial Load & Meta
  console.log('--- AUDIT STEP 1: Initial Page Load & Resources ---');
  await page.goto('http://localhost:8001/', { waitUntil: 'networkidle2' });
  const title = await page.title();
  console.log(`Page Title: "${title}"`);

  // Check 404s
  if (network4xx5xx.length > 0) {
    console.log(`❌ 4xx/5xx Network Failures on load:`, network4xx5xx);
    findings.push({
      category: 'Network / Assets',
      severity: 'Medium',
      issue: 'Missing Static Assets / 404 Responses',
      details: network4xx5xx.map(f => `${f.status} on ${f.url}`).join('; ')
    });
  } else {
    console.log('✅ No 4xx/5xx requests on initial load.');
  }

  // Check broken images
  const brokenImages = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('img'))
      .filter(img => (!img.naturalWidth && img.complete) || img.src === window.location.href)
      .map(img => ({ id: img.id, class: img.className, src: img.src }));
  });
  if (brokenImages.length > 0) {
    console.log(`❌ Broken / Self-referencing Images detected:`, brokenImages);
    findings.push({
      category: 'UI / Images',
      severity: 'Medium',
      issue: 'Image elements with empty src or failed render',
      details: brokenImages.map(b => `id="${b.id}", src="${b.src}"`).join('; ')
    });
  } else {
    console.log('✅ All rendered images have valid naturalWidth.');
  }

  // 2. Filter Buttons Testing
  console.log('\n--- AUDIT STEP 2: Filter Chips & Catalog Count ---');
  const filterChips = await page.evaluate(() => {
    return Array.from(document.querySelectorAll('.filter-chip')).map(b => ({
      key: b.getAttribute('data-filter'),
      label: b.innerText.trim()
    }));
  });
  console.log(`Found ${filterChips.length} filter chips:`, filterChips.map(c => c.key));

  for (const chip of filterChips) {
    await page.evaluate((k) => setFilter(k), chip.key);
    await sleep(250);
    const count = (await page.$$('#cardsContainer .prop-card')).length;
    const countText = await page.evaluate(() => document.getElementById('visibleCount')?.innerText);
    const totalText = await page.evaluate(() => document.getElementById('totalVisibleCount')?.innerText);
    console.log(`Filter [${chip.key}]: ${count} cards in DOM (Counter: ${countText} of ${totalText})`);
    if (count === 0 && chip.key !== 'land') {
      findings.push({
        category: 'Filters',
        severity: 'High',
        issue: `Filter '${chip.key}' returned 0 properties!`,
        details: `Filter key ${chip.key} did not match any items in the catalogue.`
      });
    }
  }
  // Reset filter to all
  await page.evaluate(() => setFilter('all'));
  await sleep(200);

  // 3. Search & Sorting
  console.log('\n--- AUDIT STEP 3: Search Input & Sorting ---');
  await page.evaluate(() => handleSearch('Naroda'));
  await sleep(300);
  const searchNarodaCount = (await page.$$('#cardsContainer .prop-card')).length;
  console.log(`Search 'Naroda': ${searchNarodaCount} cards displayed`);
  if (searchNarodaCount === 0) {
    findings.push({
      category: 'Search',
      severity: 'High',
      issue: "Search for valid micro-market 'Naroda' returned 0 results",
      details: 'Search filtering failed to match properties in Naroda.'
    });
  }

  // Clear search
  await page.evaluate(() => handleSearch(''));
  await sleep(200);

  // Sort tests
  const sortModes = ['featured', 'price_asc', 'price_desc'];
  for (const mode of sortModes) {
    await page.evaluate((m) => {
      document.getElementById('sortSelect').value = m;
      handleSort();
    }, mode);
    await sleep(200);
    const firstPrice = await page.evaluate(() => {
      return document.querySelector('#cardsContainer .prop-card .text-2xl')?.innerText.trim();
    });
    console.log(`Sort [${mode}]: Top property price is ${firstPrice}`);
  }

  // 4. Modals Testing
  console.log('\n--- AUDIT STEP 4: Modals (Gallery, Due Diligence, WhatsApp) ---');
  
  // Test Image Lightbox Modal
  const firstAuctionId = await page.evaluate(() => allProperties[0]?.auctionId);
  console.log(`Testing modals on Property #${firstAuctionId}...`);

  // Open Gallery
  await page.evaluate((id) => openGalleryModal(id, 0), firstAuctionId);
  await sleep(300);
  const galleryOpen = await page.evaluate(() => {
    const m = document.getElementById('imageModal');
    return m && !m.classList.contains('hidden') && window.getComputedStyle(m).display !== 'none';
  });
  console.log(`Gallery Modal opened: ${galleryOpen}`);
  if (!galleryOpen) {
    findings.push({
      category: 'Modals',
      severity: 'High',
      issue: 'Image Gallery Lightbox Modal fails to open',
      details: 'Calling openGalleryModal did not remove the hidden class or show #imageModal'
    });
  } else {
    // Test Next Photo in Gallery
    const initialImgSrc = await page.evaluate(() => document.getElementById('imageModalImg')?.src);
    await page.evaluate(() => nextModalPhoto(new Event('click')));
    await sleep(200);
    const nextImgSrc = await page.evaluate(() => document.getElementById('imageModalImg')?.src);
    console.log(`Gallery Photo Next test: ${initialImgSrc !== nextImgSrc ? 'Photo changed' : 'Photo did NOT change'}`);
    await page.evaluate(() => closeImageModal());
    await sleep(200);
  }

  // Open Detail Modal
  await page.evaluate((id) => openDetailModal(id), firstAuctionId);
  await sleep(300);
  const detailOpen = await page.evaluate(() => {
    const m = document.getElementById('propertyDetailModal');
    return m && !m.classList.contains('hidden') && window.getComputedStyle(m).display !== 'none';
  });
  console.log(`Property Detail Modal opened: ${detailOpen}`);
  if (!detailOpen) {
    findings.push({
      category: 'Modals',
      severity: 'High',
      issue: 'Property Detail Modal fails to open',
      details: 'Calling openDetailModal did not show #propertyDetailModal'
    });
  } else {
    await page.evaluate(() => closeDetailModal());
    await sleep(200);
  }

  // Open WhatsApp Modal
  await page.evaluate(() => openWhatsAppModal('9824901234', 'Test Property', '910001', '₹50,00,000'));
  await sleep(300);
  const waOpen = await page.evaluate(() => {
    const m = document.getElementById('whatsappModal');
    return m && !m.classList.contains('hidden') && window.getComputedStyle(m).display !== 'none';
  });
  console.log(`WhatsApp Modal opened: ${waOpen}`);
  if (!waOpen) {
    findings.push({
      category: 'Modals',
      severity: 'Medium',
      issue: 'WhatsApp Modal fails to open',
      details: 'Calling openWhatsAppModal did not show #whatsappModal'
    });
  } else {
    await page.evaluate(() => closeWhatsAppModal());
    await sleep(200);
  }

  // 5. Scraper Drawer
  console.log('\n--- AUDIT STEP 5: Scraper Drawer & Console ---');
  await page.evaluate(() => toggleScraperConsole());
  await sleep(300);
  const scraperOpen = await page.evaluate(() => {
    const m = document.getElementById('scraperConsoleDrawer');
    return m && !m.classList.contains('hidden');
  });
  console.log(`Scraper Drawer toggled open: ${scraperOpen}`);
  if (!scraperOpen) {
    findings.push({
      category: 'Features',
      severity: 'Low',
      issue: 'Scraper Console Drawer toggle failed',
      details: 'toggleScraperConsole did not reveal #scraperConsoleDrawer'
    });
  } else {
    await page.evaluate(() => toggleScraperConsole());
    await sleep(200);
  }

  // 6. AI Chat Advisor Deep Testing
  console.log('\n--- AUDIT STEP 6: AI Chat Advisor In-Depth ---');
  await page.evaluate(() => toggleAiChat());
  await sleep(300);
  const chatOpen = await page.evaluate(() => {
    const m = document.getElementById('aiChatWindow');
    return m && !m.classList.contains('hidden');
  });
  console.log(`AI Chat Window opened: ${chatOpen}`);

  const testPrompts = [
    { label: 'Greeting', prompt: 'hi there' },
    { label: 'Paldi Locality', prompt: 'properties in paldi' },
    { label: 'Budget Search', prompt: 'flats under 35 lakhs' },
    { label: 'Symbolic Possession', prompt: 'symbolic properties' },
    { label: 'Specific ID', prompt: 'tell me about #910001' }
  ];

  for (const t of testPrompts) {
    console.log(`Testing Chat Prompt [${t.label}]: "${t.prompt}"...`);
    const beforeCount = await page.evaluate(() => document.querySelectorAll('#aiChatMessages > div').length);

    await page.evaluate((p) => {
      document.getElementById('aiChatInput').value = p;
      handleChatSubmit(new Event('submit'));
    }, t.prompt);

    // Wait for response
    let responded = false;
    for (let wait = 0; wait < 12; wait++) {
      await sleep(500);
      const afterCount = await page.evaluate(() => document.querySelectorAll('#aiChatMessages > div').length);
      const hasTyping = await page.evaluate(() => !!document.getElementById('typingIndicator'));
      if (afterCount > beforeCount + 1 && !hasTyping) {
        responded = true;
        break;
      }
    }

    if (!responded) {
      console.log(`❌ Timeout or no response for prompt: "${t.prompt}"`);
      findings.push({
        category: 'Chatbot',
        severity: 'Critical',
        issue: `Chatbot failed to respond to prompt: "${t.prompt}"`,
        details: 'Typing indicator remained or no response bubble was added.'
      });
    } else {
      const lastReply = await page.evaluate(() => {
        const msgs = document.querySelectorAll('#aiChatMessages > div');
        const last = msgs[msgs.length - 1];
        return {
          text: last.innerText.slice(0, 150),
          cardsCount: last.querySelectorAll('.truncate').length
        };
      });
      console.log(`✅ Received response: "${lastReply.text.replace(/\n/g, ' ')}" (Cards: ${lastReply.cardsCount})`);

      if (t.label === 'Greeting' && lastReply.cardsCount > 0) {
        findings.push({
          category: 'Chatbot',
          severity: 'Medium',
          issue: "Chatbot returns property cards for generic greeting 'hi there'",
          details: 'Should reply with friendly guidance instead of arbitrary properties.'
        });
      }

      if (t.label === 'Paldi Locality' && lastReply.cardsCount > 0) {
        const cardTitles = await page.evaluate(() => {
          const msgs = document.querySelectorAll('#aiChatMessages > div');
          const last = msgs[msgs.length - 1];
          return Array.from(last.querySelectorAll('.truncate')).map(el => el.innerText);
        });
        const hasPaldi = cardTitles.some(t => t.toLowerCase().includes('paldi'));
        console.log(`Paldi check in returned cards: ${hasPaldi ? 'PASSED' : 'FAILED (Returned: ' + cardTitles.join(', ') + ')'}`);
        if (!hasPaldi) {
          findings.push({
            category: 'Chatbot',
            severity: 'High',
            issue: "Chatbot query 'properties in paldi' did not return properties in Paldi",
            details: `Returned assets: ${cardTitles.join('; ')}`
          });
        }
      }
    }
  }

  // 7. Mobile Viewport Responsiveness
  console.log('\n--- AUDIT STEP 7: Mobile Responsiveness (375x812 iPhone X) ---');
  await page.setViewport({ width: 375, height: 812 });
  await sleep(500);
  const mobileHorizontalScroll = await page.evaluate(() => {
    return document.documentElement.scrollWidth > window.innerWidth;
  });
  console.log(`Horizontal scrollbar on mobile (375px): ${mobileHorizontalScroll ? 'YES (Overflow bug!)' : 'NO (Clean)'}`);
  if (mobileHorizontalScroll) {
    findings.push({
      category: 'UI / Mobile',
      severity: 'Medium',
      issue: 'Horizontal viewport overflow on mobile screens (375px)',
      details: 'document.documentElement.scrollWidth exceeds window.innerWidth, causing horizontal scrolling.'
    });
  }

  await browser.close();

  console.log('\n===============================================================');
  console.log(`📋 AUDIT COMPLETE - ${findings.length} TOTAL ISSUES DISCOVERED:`);
  console.log('===============================================================');
  findings.forEach((f, i) => {
    console.log(`${i+1}. [${f.severity}] [${f.category}] ${f.issue}`);
    console.log(`   Details: ${f.details}\n`);
  });

  return findings;
}

runComprehensiveAudit().catch(console.error);
