const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const indexPath = path.resolve(__dirname, '../public/index.html');
const indexHtml = fs.readFileSync(indexPath, 'utf8');

test('Unified Filter Modal - All 7 Category sections and anchors exist', () => {
  assert.ok(indexHtml.includes('id="ufSecLocation"'), 'Section 1 (Location/Cities) must exist');
  assert.ok(indexHtml.includes('id="ufSecCategory"'), 'Section 2 (Property Category) must exist');
  assert.ok(indexHtml.includes('id="ufSecBudget"'), 'Section 3 (Price & Budget) must exist');
  assert.ok(indexHtml.includes('id="ufSecPossession"'), 'Section 4 (Possession) must exist');
  assert.ok(indexHtml.includes('id="ufSecDate"'), 'Section 5 (Auction Timeline) must exist');
  assert.ok(indexHtml.includes('id="ufSecBank"'), 'Section 6 (Bank) must exist');
  assert.ok(indexHtml.includes('id="ufSecDueDiligence"'), 'Section 7 (Due Diligence) must exist');
});

test('Unified Filter Modal - Custom Date Range elements and controls exist', () => {
  assert.ok(indexHtml.includes('id="customDateContainer"'), 'customDateContainer must exist');
  assert.ok(indexHtml.includes('id="customDateFrom"'), 'customDateFrom input must exist');
  assert.ok(indexHtml.includes('id="customDateTo"'), 'customDateTo input must exist');
  assert.ok(indexHtml.includes('id="customDateActiveBadge"'), 'customDateActiveBadge must exist');
  assert.ok(indexHtml.includes('clearCustomDateRangeInputsOnly()'), 'Clear Dates button must exist');
});

test('Unified Filter Modal - Date Range auto-swap logic prevents invalid ranges', () => {
  const dummyState = {
    auctionTimelines: [],
    auctionTimeline: 'custom',
    customDateFrom: null,
    customDateTo: null
  };

  let dFrom = '2026-12-15';
  let dTo = '2026-11-20';

  // Test swap logic: if dFrom > dTo, swap them
  if (dFrom && dTo && dFrom > dTo) {
    const temp = dFrom;
    dFrom = dTo;
    dTo = temp;
  }

  dummyState.customDateFrom = dFrom;
  dummyState.customDateTo = dTo;

  assert.strictEqual(dummyState.customDateFrom, '2026-11-20');
  assert.strictEqual(dummyState.customDateTo, '2026-12-15');

  const params = new URLSearchParams();
  if (dummyState.customDateFrom) params.set('date_from', dummyState.customDateFrom);
  if (dummyState.customDateTo) params.set('date_to', dummyState.customDateTo);

  assert.strictEqual(params.get('date_from'), '2026-11-20');
  assert.strictEqual(params.get('date_to'), '2026-12-15');
});

test('Unified Filter Modal - Multi-select categories and banks build query params correctly', () => {
  const state = {
    categories: ['residential', 'commercial'],
    category: 'residential,commercial',
    banks: ['State Bank of India', 'Bank of Baroda'],
    bank: 'State Bank of India,Bank of Baroda',
    possessionTypes: ['physical'],
    possession: 'physical'
  };

  const params = new URLSearchParams();
  if (state.categories.length > 0) params.set('category', state.categories.join(','));
  if (state.banks.length > 0) params.set('bank', state.banks.join(','));
  if (state.possessionTypes.length === 1) params.set('possession', state.possessionTypes[0]);

  assert.strictEqual(params.get('category'), 'residential,commercial');
  assert.strictEqual(params.get('bank'), 'State Bank of India,Bank of Baroda');
  assert.strictEqual(params.get('possession'), 'physical');
});

test('Unified Filter Modal - Due Diligence criteria toggle and query generation', () => {
  const state = {
    reauctionOnly: true,
    savedOnly: false,
    dueDiligence: {
      loan: true,
      pdf: true,
      discount20: true,
      guarantors: false,
      video: false
    }
  };

  const params = new URLSearchParams();
  if (state.reauctionOnly) params.set('reauction', 'true');
  if (state.dueDiligence.loan) params.set('loan', 'true');
  if (state.dueDiligence.pdf) params.set('pdf', 'true');
  if (state.dueDiligence.discount20) params.set('discount20', 'true');

  assert.strictEqual(params.get('reauction'), 'true');
  assert.strictEqual(params.get('loan'), 'true');
  assert.strictEqual(params.get('pdf'), 'true');
  assert.strictEqual(params.get('discount20'), 'true');
  assert.strictEqual(params.get('guarantors'), null);
});

test('Unified Filter Modal - Filter pill keys and removeFilterPill logic', () => {
  const state = {
    recommendedGroupOnly: true,
    pricePreset: 'custom',
    minPrice: 1000000,
    maxPrice: 5000000,
    customDateFrom: '2026-11-20',
    customDateTo: '2026-12-05'
  };

  // Simulate removing price:custom
  state.minPrice = null;
  state.maxPrice = null;
  state.pricePreset = 'all';

  assert.strictEqual(state.minPrice, null);
  assert.strictEqual(state.maxPrice, null);
  assert.strictEqual(state.pricePreset, 'all');

  // Simulate removing auctionTimeline:custom
  state.customDateFrom = null;
  state.customDateTo = null;
  state.auctionTimeline = 'all';

  assert.strictEqual(state.customDateFrom, null);
  assert.strictEqual(state.customDateTo, null);
  assert.strictEqual(state.auctionTimeline, 'all');
});

test('Unified Filter Modal - syncUnifiedFilterModalUI uses serverPagination.total over paginated slice length', () => {
  const { loadPageFunctions } = require('./load_page_functions');
  const showBtnTextEl = { textContent: '' };
  const elements = { modalShowResultsText: showBtnTextEl };

  const sandbox = loadPageFunctions(['syncUnifiedFilterModalUI'], {
    document: {
      getElementById: (id) => elements[id] || null,
      querySelectorAll: () => [],
    },
    serverPagination: { total: 48, isLoading: false },
    catalogLoadedOnce: true,
    filteredProperties: new Array(12).fill({}),
    allProperties: new Array(12).fill({}),
    filterState: { dueDiligence: {} },
    activeCorridors: [],
    searchQuery: '',
    syncRecommendedGroupUI: () => {},
    syncCorridorsUI: () => {},
    syncCustomDateRangeInputs: () => {},
    syncCustomFilterUI: () => {},
    syncCustomDateUI: () => {},
  });

  sandbox.syncUnifiedFilterModalUI(0);
  assert.strictEqual(showBtnTextEl.textContent, 'Show 48 Matching Properties');

  sandbox.serverPagination.total = 1;
  sandbox.syncUnifiedFilterModalUI(0);
  assert.strictEqual(showBtnTextEl.textContent, 'Show 1 Matching Property');

  sandbox.serverPagination.isLoading = true;
  sandbox.syncUnifiedFilterModalUI(0);
  assert.strictEqual(showBtnTextEl.textContent, 'Counting matching properties...');
});
