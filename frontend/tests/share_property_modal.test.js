const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'public', 'index.html');
const html = fs.readFileSync(htmlPath, 'utf8');

test('Property Share Modal & Direct WhatsApp / Chat Sharing', async (t) => {
  await t.test('1. propertyShareModal markup exists with preview card and action buttons', () => {
    assert.match(html, /id=["']propertyShareModal["']/);
    assert.match(html, /id=["']sharePropertyPreviewCard["']/);
    assert.match(html, /id=["']sharePreviewBank["']/);
    assert.match(html, /id=["']sharePreviewPrice["']/);
    assert.match(html, /id=["']sharePreviewTitle["']/);
    assert.match(html, /id=["']sharePreviewLocality["']/);
    assert.match(html, /id=["']sharePreviewPossession["']/);
    assert.match(html, /id=["']sharePreviewDate["']/);
    assert.match(html, /id=["']shareModalLinkInput["']/);
  });

  await t.test('2. Direct WhatsApp and chat sharing actions exist', () => {
    assert.match(html, /executeShareAction\(['"]whatsapp['"]\)/);
    assert.match(html, /executeShareAction\(['"]telegram['"]\)/);
    assert.match(html, /executeShareAction\(['"]native['"]\)/);
    assert.match(html, /executeShareAction\(['"]email['"]\)/);
    assert.match(html, /executeShareAction\(['"]copy_summary['"]\)/);
    assert.match(html, /executeShareAction\(['"]copy_link['"]\)/);
  });

  await t.test('3. JavaScript helper functions exist in script block', () => {
    assert.match(html, /function\s+openPropertyShareModal\s*\(/);
    assert.match(html, /function\s+closePropertyShareModal\s*\(/);
    assert.match(html, /function\s+buildPropertyShareMessage\s*\(/);
    assert.match(html, /function\s+executeShareAction\s*\(/);
    assert.match(html, /function\s+copyTextToClipboard\s*\(/);
  });

  await t.test('4. buildPropertyShareMessage constructs structured text with all key property facts', () => {
    const startIdx = html.indexOf('function buildPropertyShareMessage(prop) {');
    assert.ok(startIdx !== -1, 'buildPropertyShareMessage function must exist');
    const endIdx = html.indexOf('async function executeShareAction(channel) {', startIdx);
    assert.ok(endIdx !== -1, 'executeShareAction function must follow buildPropertyShareMessage');

    const fnCode = html.slice(startIdx, endIdx);

    const mockProp = {
      auctionId: '894823',
      title: '2 BHK Apartment in Bopal',
      sellerBank: 'State Bank of India',
      reservePrice: 3500000,
      priceText: '₹35.00 Lakh',
      locality: 'Bopal, Ahmedabad',
      possessionType: 'Physical Possession',
      auctionDate: '26-11-2026',
      discountPct: 25
    };

    const dummyFmtCleanPrice = (v) => '₹35.00 Lakh';
    const evalEnv = new Function('prop', 'fmtCleanPrice', `
      const window = { location: { origin: 'https://kp-auction-realty.vercel.app', pathname: '/' } };
      ${fnCode}
      return buildPropertyShareMessage(prop);
    `);

    const resultMsg = evalEnv(mockProp, dummyFmtCleanPrice);
    assert.match(resultMsg, /Bank Auction Property in Ahmedabad/);
    assert.match(resultMsg, /2 BHK Apartment in Bopal/);
    assert.match(resultMsg, /State Bank of India/);
    assert.match(resultMsg, /₹35\.00 Lakh/);
    assert.match(resultMsg, /Physical Possession/);
    assert.match(resultMsg, /26-11-2026/);
    assert.match(resultMsg, /https:\/\/kp-auction-realty\.vercel\.app\/#\/property\/894823/);
  });
});
