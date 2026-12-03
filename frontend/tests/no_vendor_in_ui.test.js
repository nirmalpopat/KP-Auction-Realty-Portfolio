const { test, describe } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const FORBIDDEN_VENDORS = [
  'hecta',
  'eauctionsindia',
  'banksauctions',
  'bankeauctions',
  'bankauctiondeals',
  'foreclosureindia',
  'auctiontiger',
  'c1india',
  'matexnet',
  'findauction',
  'baanknet',
  'bidbazaar',
  'xpertauction',
];

describe('Vendor Mention Scrubbing in UI and AI Due Diligence', () => {
  const { cleanVendorText } = loadPageFunctions(['cleanVendorText']);

  test('cleanVendorText scrubs specific user reported hecta phrase', () => {
    const raw = 'Bank of India auction listed on hecta.co (#162304).';
    const cleaned = cleanVendorText(raw);
    assert.ok(!/hecta/i.test(cleaned), `Cleaned text must not contain hecta: "${cleaned}"`);
    assert.match(cleaned, /SARFAESI/i, 'Should substitute standard SARFAESI text');
    assert.ok(cleaned.includes('162304'), 'Should retain auction record ID');
  });

  test('cleanVendorText scrubs various vendor listing phrases', () => {
    const cases = [
      {
        input: 'Property as listed on banksauctions.com with reserve price ₹50 Lakh.',
        expectedForbidden: ['banksauctions'],
      },
      {
        input: 'Foreclosure auction listed on eauctionsindia.com (#99812)',
        expectedForbidden: ['eauctionsindia'],
      },
      {
        input: 'Documents are not public on hecta.co; verify with the bank prior to bidding.',
        expectedForbidden: ['hecta'],
      },
      {
        input: 'Available on foreclosureindia.com portal',
        expectedForbidden: ['foreclosureindia'],
      },
      {
        input: 'Verified listing on auctiontiger.net',
        expectedForbidden: ['auctiontiger'],
      },
      {
        input: 'Data sourced from c1india.com e-portal',
        expectedForbidden: ['c1india'],
      },
      {
        input: 'Published on matexnet.com',
        expectedForbidden: ['matexnet'],
      },
      {
        input: 'Need an account on baanknet.com to bid',
        expectedForbidden: ['baanknet'],
      },
    ];

    for (const { input, expectedForbidden } of cases) {
      const output = cleanVendorText(input);
      for (const vendor of expectedForbidden) {
        assert.ok(
          !new RegExp(`\\b${vendor}\\b`, 'i').test(output),
          `Output "${output}" must not contain vendor "${vendor}" for input "${input}"`
        );
      }
    }
  });

  test('cleanVendorText handles empty, null and non-string values safely', () => {
    assert.strictEqual(cleanVendorText(''), '');
    assert.strictEqual(cleanVendorText(null), '');
    assert.strictEqual(cleanVendorText(undefined), '');
    assert.strictEqual(cleanVendorText('   '), '');
  });

  test('AI Due Diligence card & modal data has all vendor names eliminated', () => {
    const rawAiDueDiligence = {
      investmentScore: '7.0',
      advantages: [
        'Bank of India auction listed on hecta.co (#162304).',
        'Reserve price is 25% below market rate on banksauctions.',
      ],
      disadvantages: [
        'Survey documents are not public on hecta.co; verify with the bank before bidding.',
        'Buyer must register on eauctionsindia to download tender kit.',
      ],
      verdict: 'Good asset with statutory SARFAESI backing, as listed on hecta.',
    };

    const cleanedAdvantages = rawAiDueDiligence.advantages.map(cleanVendorText);
    const cleanedDisadvantages = rawAiDueDiligence.disadvantages.map(cleanVendorText);
    const cleanedVerdict = cleanVendorText(rawAiDueDiligence.verdict);

    for (const adv of cleanedAdvantages) {
      for (const v of FORBIDDEN_VENDORS) {
        assert.ok(!new RegExp(`\\b${v}\\b`, 'i').test(adv), `Advantage "${adv}" must not contain "${v}"`);
      }
    }

    for (const dis of cleanedDisadvantages) {
      for (const v of FORBIDDEN_VENDORS) {
        assert.ok(!new RegExp(`\\b${v}\\b`, 'i').test(dis), `Disadvantage "${dis}" must not contain "${v}"`);
      }
    }

    for (const v of FORBIDDEN_VENDORS) {
      assert.ok(!new RegExp(`\\b${v}\\b`, 'i').test(cleanedVerdict), `Verdict "${cleanedVerdict}" must not contain "${v}"`);
    }
  });

  test('public/index.html does not contain user-facing vendor placeholders or labels', () => {
    const indexPath = path.join(__dirname, '..', 'public', 'index.html');
    const html = fs.readFileSync(indexPath, 'utf8');

    // Ensure user-visible labels in modal/cards don't have hardcoded vendor names
    assert.ok(
      !html.includes('Baanknet (PSB Alliance)'),
      'modalServiceProviderName must not have hardcoded "Baanknet (PSB Alliance)"'
    );
    assert.ok(
      !html.includes('eAuctionsIndia Automated Scraper'),
      'Header/console must not reference "eAuctionsIndia Automated Scraper"'
    );
    assert.ok(
      !html.includes('Building Image from Hecta Listing'),
      'Image label must not mention "Hecta Listing"'
    );
    assert.ok(
      !html.includes('Hecta Surveyor Photo'),
      'Image label must not mention "Hecta Surveyor Photo"'
    );
  });
});
