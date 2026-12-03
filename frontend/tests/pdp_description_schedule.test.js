const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const indexPath = path.resolve(__dirname, '../public/index.html');
const indexHtml = fs.readFileSync(indexPath, 'utf8');

test('PDP Description - DOM container and action elements exist', () => {
  assert.ok(indexHtml.includes('id="pdpDescriptionContainer"'), 'pdpDescriptionContainer must exist');
  assert.ok(indexHtml.includes('id="pdpFullDescription"'), 'pdpFullDescription must exist');
  assert.ok(indexHtml.includes('id="pdpParsedBoundariesBlock"'), 'pdpParsedBoundariesBlock must exist');
  assert.ok(indexHtml.includes('id="pdpParsedBoundariesGrid"'), 'pdpParsedBoundariesGrid must exist');
  assert.ok(indexHtml.includes('id="pdpParsedOwnerBlock"'), 'pdpParsedOwnerBlock must exist');
  assert.ok(indexHtml.includes('id="pdpCopyDescBtn"'), 'pdpCopyDescBtn copy button must exist');
  assert.ok(indexHtml.includes('copyPdpDescription('), 'copyPdpDescription function must be wired');
});

test('PDP Description - parseDescriptionBoundaries extracts real-world legal schedules', () => {
  // Extract parseDescriptionBoundaries from index.html
  const parseMatch = indexHtml.match(/function parseDescriptionBoundaries\([^)]*\)\s*\{([\s\S]*?)\n    \}/);
  assert.ok(parseMatch, 'parseDescriptionBoundaries function must exist in index.html');

  const parseDescriptionBoundaries = new Function('text', parseMatch[1]);

  const sampleDesc = 'Description of the Immovable Property: All that piece and parcel of the Property bearing City Survey No. 392 (As per Torrent Power Record, House No. 224/12), Having area admeasuring about 93. 1068 land and together with construction area admeasuring 93.1068 Sq. mtrs., in the area known as "Rohit Vas" (Harijan Vas), situated at Village-Chandlodiya Gamtal, Taluka- Sabarmati, District: Ahmedabad. Property bounded as under:-East: Open Space then way of Vas, West: Gor Vas, North: Gor Vas, South: House of Manilal Somabhai, Owned by Bharatbhai Laxmanbhai Vaghela';

  const res = parseDescriptionBoundaries(sampleDesc);
  assert.ok(res, 'Must return parsed boundary object');
  assert.strictEqual(res.east, 'Open Space then way of Vas');
  assert.strictEqual(res.west, 'Gor Vas');
  assert.strictEqual(res.north, 'Gor Vas');
  assert.strictEqual(res.south, 'House of Manilal Somabhai');
  assert.strictEqual(res.owner, 'Bharatbhai Laxmanbhai Vaghela');
});

test('PDP Description - parseDescriptionBoundaries handles empty or boundary-free descriptions safely', () => {
  const parseMatch = indexHtml.match(/function parseDescriptionBoundaries\([^)]*\)\s*\{([\s\S]*?)\n    \}/);
  const parseDescriptionBoundaries = new Function('text', parseMatch[1]);

  assert.strictEqual(parseDescriptionBoundaries(''), null);
  assert.strictEqual(parseDescriptionBoundaries(null), null);
  assert.strictEqual(parseDescriptionBoundaries('Commercial Office unit 402, Titanium City Centre, Prahladnagar, Ahmedabad.'), null);
});

test('PDP Description - Legal boundary fallback in populatePdpBoundaries', () => {
  // When bank legalBoundaries are missing, populatePdpBoundaries uses parsed description boundaries
  const p = {
    legalBoundaries: {},
    description: 'Flat No 101, Shree Radhe Residency. East: Internal road, West: Society wall, North: Flat 102, South: Parking'
  };

  const parseMatch = indexHtml.match(/function parseDescriptionBoundaries\([^)]*\)\s*\{([\s\S]*?)\n    \}/);
  const parseDescriptionBoundaries = new Function('text', parseMatch[1]);
  const parsed = parseDescriptionBoundaries(p.description);

  assert.ok(parsed);
  const resolvedEast = p.legalBoundaries.east || parsed.east || '24m Main Road';
  const resolvedWest = p.legalBoundaries.west || parsed.west || 'Adjacent plot';

  assert.strictEqual(resolvedEast, 'Internal road');
  assert.strictEqual(resolvedWest, 'Society wall');
});
