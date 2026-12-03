// AI chat rendering: user and portal text must never become live HTML (SEC-XSS-FE-*),
// while the advisor's markdown keeps rendering. Run with `node --test frontend/tests`.
const test = require('node:test');
const assert = require('node:assert/strict');
const { loadPageFunctions } = require('./load_page_functions');

const CHAT_FUNCTIONS = [
  'escapeHtml', 'possessionKind', 'possessionText', 'formatMarkdown', 'safeAuctionId', 'safeImageSrc',
  'renderChatUserBubbleHtml', 'renderChatPropertyCardsHtml', 'renderChatAdvisorBubbleHtml', 'renderChatFollowupsHtml', 'renderWizardChipsHtml',
];
const page = loadPageFunctions(CHAT_FUNCTIONS);

const PAYLOADS = [
  '<script>alert(1)</script>',
  '<img src=x onerror=alert(document.cookie)>',
  '<svg/onload=alert(1)>',
  '<iframe src="javascript:alert(1)"></iframe>',
  '"><script>alert(1)</script>',
  "'); alert(1); //",
  '" onmouseover="alert(1)',
  '<a href="javascript:alert(1)">click</a>',
  '<ScRiPt>alert(1)</sCrIpT>',
  '<<script>script>alert(1)<</script>/script>',
  '`${alert(1)}`',
];

// Tags the chat renderer itself is allowed to emit.
const ALLOWED_TAGS = new Set(['div', 'span', 'strong', 'em', 'a', 'br', 'button', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'img', 'i']);
const ALLOWED_HANDLERS = [
  /^onclick="scrollToProperty\('[A-Za-z0-9_-]*'\)"$/,
  /^onclick="sendQuickPrompt\('(?:Tell me more about|Draft officer inquiry for) #[A-Za-z0-9_-]*'\)"$/,
  /^onclick="sendQuickPrompt\(this\.dataset\.prompt\)"$/,
  /^onerror="this\.onerror=null;this\.src=NO_PHOTO_PLACEHOLDER_SVG;"$/,
];

// Parses each tag's attributes the way a browser would, so text inside a quoted value is not mistaken for one.
function assertSafeHtml(html, label) {
  for (const [, tag, attrs] of html.matchAll(/<\/?([a-zA-Z][a-zA-Z0-9]*)((?:\s+[^\s"'>=]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'>]+))?)*)\s*\/?>/g)) {
    assert.ok(ALLOWED_TAGS.has(tag.toLowerCase()), `${label}: unexpected <${tag}> in ${html.slice(0, 200)}`);
    for (const [whole, name, value = ''] of attrs.matchAll(/\s+([^\s"'>=]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"'>]+))?/g)) {
      if (/^on/i.test(name)) {
        assert.ok(ALLOWED_HANDLERS.some(re => re.test(whole.trim())), `${label}: injected handler ${whole.trim()}`);
      }
      if (/^(href|src|action|formaction)$/i.test(name)) {
        assert.ok(!/^["']?\s*javascript:/i.test(value), `${label}: javascript: URL in ${whole.trim()}`);
      }
    }
  }
  const quotes = (html.match(/"/g) || []).length;
  assert.equal(quotes % 2, 0, `${label}: unbalanced attribute quotes`);
}

test('escapeHtml escapes every markup character and tolerates non-strings', () => {
  assert.equal(page.escapeHtml(`<a href="x" onclick='y'>&\`</a>`),
    '&lt;a href=&quot;x&quot; onclick=&#39;y&#39;&gt;&amp;&#96;&lt;/a&gt;');
  assert.equal(page.escapeHtml(null), '');
  assert.equal(page.escapeHtml(undefined), '');
  assert.equal(page.escapeHtml(42), '42');
  assert.equal(page.escapeHtml('Flat No 101, Ashray-9'), 'Flat No 101, Ashray-9');
});

test('formatMarkdown never emits a payload as live HTML', () => {
  for (const payload of PAYLOADS) {
    for (const wrapped of [payload, `**${payload}**`, `### ${payload}`, `> ${payload}`, `> ⚠️ ${payload}`,
      `* ${payload}`, `1. ${payload}`, `| A | B |\n|---|---|\n| ${payload} | x |\n`, `[${payload}](https://ok.example)`]) {
      const html = page.formatMarkdown(wrapped);
      assertSafeHtml(html, `formatMarkdown(${JSON.stringify(wrapped)})`);
      assert.ok(!/<script/i.test(html));
    }
  }
});

test('formatMarkdown only links http(s) URLs and keeps them inside the attribute', () => {
  assert.ok(!page.formatMarkdown('[x](javascript:alert(1))').includes('<a '));
  const html = page.formatMarkdown('[x](https://ok.example/a" onmouseover="alert(1))');
  assertSafeHtml(html, 'quote in link');
  assert.ok(!/onmouseover="/.test(html));
});

test('formatMarkdown still renders the advisor markdown', () => {
  const html = page.formatMarkdown([
    '### Day-1 Cash', '**Reserve** is *₹30L* & EMD < 10%', '> ⚠️ Verify dues', '> Note',
    '* bullet', '| Item | Amount |', '|---|---|', '| EMD | ₹3,00,000 |', '',
    'See [Bank Portal](https://www.axisbank.com/auction) or #911826',
  ].join('\n'));
  assert.match(html, /<div class="font-bold text-emerald-700[^"]*">Day-1 Cash<\/div>/);
  assert.match(html, /<strong[^>]*>Reserve<\/strong>/);
  assert.match(html, /<em[^>]*>₹30L<\/em>/);
  assert.match(html, /&amp; EMD &lt; 10%/);
  assert.match(html, /bg-amber-50[^>]*>⚠️ Verify dues<\/div>/);
  assert.match(html, /bg-emerald-50\/70[^>]*>Note<\/div>/);
  assert.match(html, /<table[^>]*>.*<th[^>]*>Item<\/th>.*<td[^>]*>₹3,00,000<\/td>/s);
  assert.match(html, /<a href="https:\/\/www\.axisbank\.com\/auction" target="_blank" rel="noopener"[^>]*>Bank Portal<\/a>/);
  assert.match(html, /onclick="scrollToProperty\('911826'\)"/);
  assertSafeHtml(html, 'normal markdown');
});

test('user bubble shows the typed text, not HTML', () => {
  for (const payload of PAYLOADS) {
    const html = page.renderChatUserBubbleHtml(payload, '10:30');
    assertSafeHtml(html, `user bubble ${payload}`);
    assert.ok(html.includes(page.escapeHtml(payload)));
  }
  assert.ok(page.renderChatUserBubbleHtml('Flats under 30 lakh', '10:30').includes('Flats under 30 lakh'));
});

test('property cards neutralise malicious listing fields', () => {
  const evil = {
    auctionId: "911826'); alert(1); //",
    title: '<img src=x onerror=alert(1)> Flat" onmouseover="alert(1)',
    reservePrice: '<script>alert(1)</script>',
    possessionType: '<b>Physical</b>',
    photos: ['javascript:alert(1)'],
    primaryPhone: '98250"><script>alert(1)</script>',
  };
  const quoteInPhoto = { auctionId: '1', title: 'ok', photos: ['https://cdn.baanknet.com/a.jpg" onerror="alert(1)'] };
  for (const admin of [false, true]) {
    const sandboxed = loadPageFunctions(CHAT_FUNCTIONS, { isAdminUser: () => admin });
    const html = sandboxed.renderChatPropertyCardsHtml([evil, quoteInPhoto]);
    assertSafeHtml(html, `cards admin=${admin}`);
    assert.ok(html.includes("scrollToProperty('911826alert1')"));
    assert.ok(!html.includes('src="javascript:'));
    assert.match(html, /href="tel:\+?[0-9]+"/);
  }
  assert.equal(page.renderChatPropertyCardsHtml([]), '');
  assert.equal(page.renderChatPropertyCardsHtml(undefined), '');
});

test('property card keeps a normal listing readable', () => {
  const html = page.renderChatPropertyCardsHtml([{
    auctionId: '911826', title: 'Flat No 101, Ashray-9, Wadaj', reservePrice: '₹39,84,000',
    possessionType: 'Physical Possession', photos: ['https://hecta.blob.core.windows.net/p/161940/a.png'],
  }]);
  assert.ok(html.includes('>Flat No 101, Ashray-9, Wadaj<'));
  assert.ok(html.includes('₹39,84,000'));
  assert.ok(html.includes('src="https://hecta.blob.core.windows.net/p/161940/a.png"'));
  assert.ok(html.includes('Physical'));
});

test('advisor bubble escapes the reply and the cards', () => {
  const html = page.renderChatAdvisorBubbleHtml({
    text: 'You asked "<script>alert(1)</script>"', matchedProperties: [{ auctionId: '1', title: '<svg/onload=alert(1)>' }],
  }, '10:31');
  assertSafeHtml(html, 'advisor bubble');
});

test('follow-up chips carry the prompt as data, never inside the onclick string', () => {
  for (const payload of PAYLOADS) {
    const html = page.renderChatFollowupsHtml([payload, 'Show physical flats']);
    assertSafeHtml(html, `followup ${payload}`);
    assert.ok(html.includes(`data-prompt="${page.escapeHtml(payload)}"`));
  }
  assert.equal(page.renderChatFollowupsHtml(undefined), '');
});

test('possession labels: stated types and not-stated', () => {
  assert.equal(page.possessionText({ possessionType: 'Physical Possession' }), 'Physical');
  assert.equal(page.possessionText({ possessionType: 'Symbolic Possession' }, 'long'), 'Symbolic Possession');
  assert.equal(page.possessionText({ possessionType: 'Possession Not Stated' }, 'long'), 'Possession Not Stated');
  assert.equal(page.possessionText({}), 'Not Stated');
  assert.equal(page.possessionKind(null), 'unknown');
});
