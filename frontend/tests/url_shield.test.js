const { test, describe } = require('node:test');
const assert = require('node:assert/strict');
const { loadPageFunctions } = require('./load_page_functions');

describe('URL Shield and Scrape Source Integrity', () => {
  const {
    cleanVendorText,
    isValidWebUrl,
    inferPortalName,
    normalizePortalDetailUrl,
    getScrapeSources,
    renderPdpScrapeSourcesHtml,
  } = loadPageFunctions([
    'cleanVendorText',
    'isValidWebUrl',
    'inferPortalName',
    'normalizePortalDetailUrl',
    'getScrapeSources',
    'renderPdpScrapeSourcesHtml',
  ]);

  test('cleanVendorText strictly preserves pure URLs without replacing domain names', () => {
    const testUrls = [
      'https://www.eauctionsindia.com/properties/894823',
      'https://hecta.co/property/2bhk-flat-in-ahmedabad',
      'https://banksauctions.com/properties/12345',
      'https://cdn.eauctionsindia.com/documents/notice.pdf',
      'https://findauction.in/auction/sbi/flat-123',
      'https://www.auctiontiger.in/details-page/471783/',
      'https://baanknet.com/property-detail/123/abcd',
    ];

    for (const url of testUrls) {
      const output = cleanVendorText(url);
      assert.strictEqual(
        output,
        url,
        `cleanVendorText must preserve pure URL intact. Got "${output}" for "${url}"`
      );
      assert.ok(
        !output.includes('official bank portal'),
        `URL must not contain dummy "official bank portal" string: "${output}"`
      );
    }
  });

  test('cleanVendorText protects embedded URLs in mixed text while scrubbing surrounding vendor keywords', () => {
    const input = 'Portal: eauctionsindia.com | Source: https://www.eauctionsindia.com/properties/894823';
    const output = cleanVendorText(input);

    assert.ok(
      output.includes('https://www.eauctionsindia.com/properties/894823'),
      `Embedded URL must remain completely untouched: "${output}"`
    );
    assert.ok(
      !output.includes('https://www.official bank portal'),
      `Must not produce broken URL with spaces: "${output}"`
    );
  });

  test('isValidWebUrl strictly validates URLs and rejects spaces and dummy domain names', () => {
    assert.strictEqual(isValidWebUrl('https://www.eauctionsindia.com/properties/894823'), true);
    assert.strictEqual(isValidWebUrl('https://hecta.co/property/flat-1'), true);
    assert.strictEqual(isValidWebUrl('https://cdn.eauctionsindia.com/file.pdf'), true);

    // Corrupted / invalid URLs
    assert.strictEqual(isValidWebUrl('https://www.official bank portal/properties/894823'), false);
    assert.strictEqual(isValidWebUrl('https://www.official%20bank%20portal/properties/894823'), false);
    assert.strictEqual(isValidWebUrl('official bank portal'), false);
    assert.strictEqual(isValidWebUrl(''), false);
    assert.strictEqual(isValidWebUrl(null), false);
    assert.strictEqual(isValidWebUrl(undefined), false);
  });

  test('normalizePortalDetailUrl repairs legacy corrupted official bank portal URLs', () => {
    const corrupted = 'https://www.official bank portal/properties/894823';
    const repaired = normalizePortalDetailUrl(corrupted);
    assert.strictEqual(repaired, 'https://www.eauctionsindia.com/properties/894823');

    const corruptedCdn = 'https://cdn.official bank portal/documents/notice.pdf';
    const repairedCdn = normalizePortalDetailUrl(corruptedCdn);
    assert.strictEqual(repairedCdn, 'https://cdn.eauctionsindia.com/documents/notice.pdf');

    const corruptedFci = 'https://official bank portal/auction/ahmedabad/2437454';
    const repairedFci = normalizePortalDetailUrl(corruptedFci);
    assert.strictEqual(repairedFci, 'https://foreclosureindia.com/auction/ahmedabad/2437454');
  });

  test('getScrapeSources returns legitimate portal names and valid clickable URLs for Property 894823', () => {
    const prop894823 = {
      id: 1357,
      propertyId: 'eauc_894823',
      auctionId: '894823',
      source: 'eAuctionsIndia',
      serviceProvider: 'drt.auctiontiger.net',
      detailUrl: 'https://www.eauctionsindia.com/properties/894823',
      mergedPortalSources: [
        {
          auctionId: '894823',
          propertyId: 'eauc_894823',
          source: 'eAuctionsIndia',
          detailUrl: 'https://www.eauctionsindia.com/properties/894823',
          role: 'PRIMARY',
        },
        {
          auctionId: '897170',
          propertyId: 'eauc_897170',
          source: 'eAuctionsIndia',
          detailUrl: 'https://www.eauctionsindia.com/properties/897170',
          role: 'MERGED_SIBLING',
          matchReason: 'PRICE_BANK_BORROWER_MATCH',
        },
      ],
    };

    const sources = getScrapeSources(prop894823);
    assert.strictEqual(sources.length, 2);

    const primary = sources.find((s) => s.role === 'PRIMARY');
    assert.ok(primary, 'Must find primary source');
    assert.strictEqual(primary.source, 'eAuctionsIndia');
    assert.strictEqual(primary.detailUrl, 'https://www.eauctionsindia.com/properties/894823');
    assert.strictEqual(primary.auctionId, '894823');

    const sibling = sources.find((s) => s.role === 'MERGED_SIBLING');
    assert.ok(sibling, 'Must find sibling source');
    assert.strictEqual(sibling.source, 'eAuctionsIndia');
    assert.strictEqual(sibling.detailUrl, 'https://www.eauctionsindia.com/properties/897170');
    assert.strictEqual(sibling.auctionId, '897170');
  });

  test('getScrapeSources auto-heals corrupted dummy sources and broken URLs', () => {
    const brokenProp = {
      id: 1357,
      propertyId: 'eauc_894823',
      auctionId: '894823',
      source: 'official bank portal',
      detailUrl: 'https://www.eauctionsindia.com/properties/894823',
      mergedPortalSources: [
        {
          auctionId: '894823',
          propertyId: 'eauc_894823',
          source: 'official bank portal',
          detailUrl: 'https://www.official bank portal/properties/894823',
          role: 'PRIMARY',
        },
      ],
    };

    const sources = getScrapeSources(brokenProp);
    assert.strictEqual(sources.length, 1);
    assert.strictEqual(sources[0].source, 'eAuctionsIndia');
    assert.strictEqual(sources[0].detailUrl, 'https://www.eauctionsindia.com/properties/894823');
    assert.ok(isValidWebUrl(sources[0].detailUrl), 'Repaired URL must be valid');
  });
});
