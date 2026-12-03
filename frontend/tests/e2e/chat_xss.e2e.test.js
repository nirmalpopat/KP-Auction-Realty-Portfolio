// Browser end-to-end: XSS payloads typed into the AI chat must not run and must show as plain text
// (SEC-XSS-E2E-*). Needs a running site and Chrome:
//   E2E_BASE_URL=http://127.0.0.1:8001 CHROME_PATH=/path/to/chrome node --test frontend/tests/e2e
const test = require('node:test');
const assert = require('node:assert/strict');
const { BASE_URL, e2eSkipReason, launchBrowser } = require('./_e2e_helpers');

const SKIP = e2eSkipReason();

const PAYLOADS = [
  '<script>window.__xss = (window.__xss || 0) + 1</script>',
  '<img src=x onerror="window.__xss=(window.__xss||0)+1">',
  '<svg/onload="window.__xss=(window.__xss||0)+1">',
  '"><img src=x onerror="window.__xss=(window.__xss||0)+1">',
  "'); window.__xss=(window.__xss||0)+1; //",
];

test('chat payloads never execute and render as text', { skip: SKIP, timeout: 180000 }, async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    const dialogs = [];
    page.on('dialog', async d => { dialogs.push(d.message()); await d.dismiss(); });
    await page.evaluateOnNewDocument(() => {
      window.__xss = 0;
      window.alert = window.confirm = window.prompt = () => { window.__xss += 1; };
    });
    await page.goto(BASE_URL, { waitUntil: 'networkidle2', timeout: 60000 });
    await page.waitForFunction(() => typeof window.sendQuickPrompt === 'function', { timeout: 30000 });

    for (const payload of PAYLOADS) {
      const before = await page.$$eval('#aiChatMessages > div', els => els.length);
      await page.evaluate(text => window.sendQuickPrompt(text), payload);
      // One user bubble plus one advisor bubble.
      await page.waitForFunction(n => document.querySelectorAll('#aiChatMessages > div').length >= n + 2,
        { timeout: 60000 }, before);
      await new Promise(r => setTimeout(r, 300));

      const report = await page.evaluate(() => {
        const box = document.getElementById('aiChatMessages');
        const followups = document.getElementById('aiChatFollowups');
        const injected = [...box.querySelectorAll('script, svg, iframe, img[src="x"]'),
          ...followups.querySelectorAll('script, svg, iframe, img')]
          .filter(el => !el.closest('[data-lucide]') && !el.matches('svg.lucide, svg.lucide *'));
        const handlers = [...box.querySelectorAll('*'), ...followups.querySelectorAll('*')]
          .flatMap(el => [...el.attributes].filter(a => /^on/i.test(a.name)).map(a => a.value))
          .filter(v => !/^(scrollToProperty\('[\w-]*'\)|sendQuickPrompt\(this\.dataset\.prompt\)|sendQuickPrompt\('(Tell me more about|Draft officer inquiry for) #[\w-]*'\)|this\.onerror=null;this\.src=NO_PHOTO_PLACEHOLDER_SVG;)$/.test(v));
        const userBubbles = [...box.children].filter(el => el.classList.contains('items-end'));
        return {
          xss: window.__xss,
          injected: injected.map(el => el.outerHTML.slice(0, 120)),
          handlers,
          lastUserText: userBubbles.length ? userBubbles[userBubbles.length - 1].innerText : '',
        };
      });
      assert.equal(report.xss, 0, `payload executed: ${payload}`);
      assert.deepEqual(report.injected, [], `injected element for ${payload}`);
      assert.deepEqual(report.handlers, [], `injected handler for ${payload}`);
      assert.ok(report.lastUserText.includes(payload.trim().slice(0, 12)), `user text not shown as text for ${payload}`);
    }
    assert.deepEqual(dialogs, []);
  } finally {
    await browser.close();
  }
});
