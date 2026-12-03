const { test } = require('node:test');
const assert = require('node:assert/strict');
const { loadPageFunctions } = require('./load_page_functions');

const {
  parseSearchQueryTerms,
  normalizeSearchText,
  propertyMatchesSearchQuery,
  levenshteinDistance,
  termMatchesHaystack,
  scorePropertySearchMatch,
  fuzzyEditThreshold,
} = loadPageFunctions([
  'normalizeSearchText',
  'parseSearchQueryTerms',
  'levenshteinDistance',
  'fuzzyEditThreshold',
  'expandSearchTermAliases',
  'termMatchesHaystack',
  'buildPropertySearchHaystack',
  'propertyMatchesSearchQuery',
  'scorePropertySearchMatch',
]);

const sampleProperty = {
  title: 'Residential Flat in Paldi',
  bank: 'State Bank of India',
  branch: 'Paldi Branch',
  city: 'Ahmedabad',
  projectName: 'Swaminarayan Residency',
  propertyAddress: 'Plot-12/A, Near Swaminarayan Temple',
  auctionId: '891198',
  borrower: 'Rajesh Kumar',
  description: '2 BHK flat on 3rd floor',
  assetCategory: 'Residential',
};

test('parseSearchQueryTerms splits words and strips leading hash', () => {
  assert.equal(parseSearchQueryTerms('flat paldi').join(' '), 'flat paldi');
  assert.equal(parseSearchQueryTerms('#891198').join(' '), '891198');
  assert.equal(parseSearchQueryTerms('  ').length, 0);
});

test('propertyMatchesSearchQuery requires all terms (AND)', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'flat paldi', false), true);
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'flat vadodara', false), false);
});

test('propertyMatchesSearchQuery finds auction id with hash prefix', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, '#891198', false), true);
});

test('normalizeSearchText treats hyphens and slashes as word breaks', () => {
  const hay = normalizeSearchText('Plot-12/A');
  assert.ok(hay.includes('plot'));
  assert.ok(hay.includes('12'));
  assert.ok(hay.includes('a'));
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'plot 12', false), true);
});

test('levenshteinDistance handles basic edits', () => {
  assert.equal(levenshteinDistance('paldi', 'paldi'), 0);
  assert.equal(levenshteinDistance('paldi', 'palady'), 2);
  assert.equal(levenshteinDistance('ahmedabad', 'ahmdabad'), 1);
  assert.equal(levenshteinDistance('abcdef', 'x'), 99); // length-bound skip
});

test('fuzzyEditThreshold scales with term length', () => {
  assert.equal(fuzzyEditThreshold(2), 0);
  assert.equal(fuzzyEditThreshold(4), 1);
  assert.equal(fuzzyEditThreshold(7), 2);
});

test('fuzzy: locality typo still matches (palady → paldi)', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'palady', false), true);
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'paldy flat', false), true);
});

test('fuzzy: city typo still matches (ahmdabad → ahmedabad)', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'ahmdabad', false), true);
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'ahemdabad', false), true);
});

test('fuzzy: category / spelling aliases (residensial, appartment)', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'residensial', false), true);
  const aptProp = { ...sampleProperty, title: '2 BHK Apartment in Paldi' };
  assert.equal(propertyMatchesSearchQuery(aptProp, 'appartment', false), true);
});

test('alias: sbi matches State Bank of India', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'sbi paldi', false), true);
});

test('fuzzy: does not match unrelated gibberish', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'zzzzqqq', false), false);
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'mumbai', false), false);
});

test('short tokens stay exact-only (no false fuzzy on 3 letters)', () => {
  // "xyz" should not fuzzy-match "flat" / "paldi"
  assert.equal(propertyMatchesSearchQuery(sampleProperty, 'xyz', false), false);
  assert.equal(termMatchesHaystack('sbi', 'state bank of india', ['state', 'bank', 'of', 'india']), true);
});

test('scorePropertySearchMatch ranks exact better than fuzzy', () => {
  const exact = scorePropertySearchMatch(sampleProperty, 'paldi', false);
  const fuzzy = scorePropertySearchMatch(sampleProperty, 'palady', false);
  assert.ok(exact < fuzzy, `exact ${exact} should beat fuzzy ${fuzzy}`);
});

test('auction id soft prefix still works', () => {
  assert.equal(propertyMatchesSearchQuery(sampleProperty, '8911', false), true);
});
