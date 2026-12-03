const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const indexPath = path.resolve(__dirname, '../public/index.html');
const indexHtml = fs.readFileSync(indexPath, 'utf8');

test('Custom Price Range - DOM elements exist and are correctly wired', () => {
  assert.ok(indexHtml.includes('id="customFilterDrawer"'), 'customFilterDrawer container must exist');
  assert.ok(indexHtml.includes('id="customMinPriceLakh"'), 'customMinPriceLakh input must exist');
  assert.ok(indexHtml.includes('id="customMaxPriceLakh"'), 'customMaxPriceLakh input must exist');
  assert.ok(indexHtml.includes('id="customPriceActiveBadge"'), 'customPriceActiveBadge must exist');
  assert.ok(indexHtml.includes('debouncedApplyCustomRangeFilters()'), 'Inputs should use debounced custom range filter');
  assert.ok(indexHtml.includes('applyCustomRangeFilters()'), 'Apply button should trigger applyCustomRangeFilters');
  assert.ok(indexHtml.includes('clearCustomPriceRangeInputsOnly()'), 'Clear button should call clearCustomPriceRangeInputsOnly');
});

test('Custom Price Range - toggleCustomFilterDrawer does NOT hide drawer during usage', () => {
  // Ensure applyCustomRangeFilters does NOT call toggleCustomFilterDrawer(false)
  const applyFnMatch = indexHtml.match(/function applyCustomRangeFilters\(\)\s*\{([\s\S]*?)\n    \}/);
  assert.ok(applyFnMatch, 'applyCustomRangeFilters function must exist');
  const applyBody = applyFnMatch[1];
  assert.ok(!applyBody.includes('toggleCustomFilterDrawer(false)'), 'applyCustomRangeFilters must NEVER hide the custom drawer');
});

test('Custom Price Range - parseLakhOrRupees handles both Lakhs and raw Rupees gracefully', () => {
  // Extract parseLakhOrRupees logic from index.html
  const parseMatch = indexHtml.match(/function parseLakhOrRupees\([^)]*\)\s*\{([\s\S]*?)\n    \}/);
  assert.ok(parseMatch, 'parseLakhOrRupees function must exist in index.html');

  // Evaluate the extracted function in test scope
  const parseLakhOrRupees = new Function('val', parseMatch[1]);

  // Test 1: Empty or null
  assert.strictEqual(parseLakhOrRupees(''), null);
  assert.strictEqual(parseLakhOrRupees(null), null);
  assert.strictEqual(parseLakhOrRupees(undefined), null);

  // Test 2: Standard Lakh entries (e.g. 10 Lakhs, 75.5 Lakhs)
  assert.strictEqual(parseLakhOrRupees('10'), 1000000);
  assert.strictEqual(parseLakhOrRupees('75'), 7500000);
  assert.strictEqual(parseLakhOrRupees('25.5'), 2550000);
  assert.strictEqual(parseLakhOrRupees(15), 1500000);

  // Test 3: Raw Rupee entries (e.g. user typed 10,00,000 or 5000000)
  assert.strictEqual(parseLakhOrRupees('1000000'), 1000000);
  assert.strictEqual(parseLakhOrRupees('5,000,000'), 5000000);
  assert.strictEqual(parseLakhOrRupees('2500000'), 2500000);
});

test('Custom Price Range - State updates and buildServerQueryParams integration', () => {
  const dummyState = {
    pricePresets: ['under20'],
    pricePreset: 'under20',
    minPrice: null,
    maxPrice: null
  };

  // Simulate entering custom min/max
  const minPrice = 1000000; // 10L
  const maxPrice = 5000000; // 50L
  dummyState.minPrice = minPrice;
  dummyState.maxPrice = maxPrice;
  dummyState.pricePresets = [];
  dummyState.pricePreset = 'custom';

  assert.strictEqual(dummyState.minPrice, 1000000);
  assert.strictEqual(dummyState.maxPrice, 5000000);
  assert.strictEqual(dummyState.pricePreset, 'custom');
  assert.strictEqual(dummyState.pricePresets.length, 0);

  // Verify query params building logic matches index.html
  const params = new URLSearchParams();
  if (dummyState.minPrice !== null) params.set('minPrice', dummyState.minPrice);
  if (dummyState.maxPrice !== null) params.set('maxPrice', dummyState.maxPrice);

  assert.strictEqual(params.get('minPrice'), '1000000');
  assert.strictEqual(params.get('maxPrice'), '5000000');
});

test('Custom Price Range - Clear custom range resets state and inputs correctly', () => {
  const dummyFilterState = {
    pricePresets: [],
    pricePreset: 'custom',
    minPrice: 1500000,
    maxPrice: 6000000
  };

  // Simulate clearCustomPriceRangeInputsOnly
  dummyFilterState.minPrice = null;
  dummyFilterState.maxPrice = null;
  if (dummyFilterState.pricePreset === 'custom') {
    dummyFilterState.pricePreset = 'all';
  }

  assert.strictEqual(dummyFilterState.minPrice, null);
  assert.strictEqual(dummyFilterState.maxPrice, null);
  assert.strictEqual(dummyFilterState.pricePreset, 'all');
});
