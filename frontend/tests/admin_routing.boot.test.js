// Admin #/admin deep-link boot guards (TC-ADM-010, J-04-02). Runs without a browser.
// node --test frontend/tests/admin_routing.boot.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');
const html = fs.readFileSync(INDEX_HTML, 'utf8');

function isAdminHashRouteWith(hash) {
  const sandbox = loadPageFunctions(['isAdminHashRoute'], {
    window: { location: { hash } },
  });
  return sandbox.isAdminHashRoute();
}

test('index.html ships early kp-boot-admin guard for admin hash routes', () => {
  assert.match(html, /kp-boot-admin/);
  assert.match(html, /html\.kp-boot-admin #catalogViewSection/);
  assert.match(html, /Prevent property-catalog flash on admin \/ PDP deep-links/);
});

test('index.html ships early kp-boot-pdp guard for property deep-links', () => {
  assert.match(html, /kp-boot-pdp/);
  assert.match(html, /html\.kp-boot-pdp #catalogViewSection/);
  assert.match(html, /Property deep-link: hide homepage catalog until PDP opens/);
  assert.match(html, /function isPropertyHashRoute\(\)/);
  assert.match(html, /clearPdpBootGuard\(\)/);
});

test('DOMContentLoaded skips loadProperties when opening #/admin (no catalog flash)', () => {
  assert.match(
    html,
    /Admin deep-link \/admin-portal: skip catalog boot[\s\S]*?isAdminBootRoute\(\)[\s\S]*?return;\s*\}/,
  );
  // Admin path returns before loadProperties; property deep-link may call loadProperties afterward.
  assert.match(
    html,
    /isAdminBootRoute\(\)[\s\S]*?return;[\s\S]*?isPropertyHashRoute\(\)[\s\S]*?loadProperties\(\)/,
  );
  assert.doesNotMatch(html, /setTimeout\(\(\)\s*=>\s*\{[\s\S]{0,400}openAdminScreen\(false\)/);
});

test('handleHashChange routes #/admin to openAdminScreen', () => {
  assert.match(html, /function handleHashChange\(\)[\s\S]*isAdminHashRoute\(\)[\s\S]*openAdminScreen\(false\)/);
});

test('isAdminHashRoute accepts #/admin and #admin only', () => {
  assert.equal(isAdminHashRouteWith('#/admin'), true);
  assert.equal(isAdminHashRouteWith('#/admin/'), true);
  assert.equal(isAdminHashRouteWith('#admin'), true);
  assert.equal(isAdminHashRouteWith(''), false);
  assert.equal(isAdminHashRouteWith('#/'), false);
  assert.equal(isAdminHashRouteWith('#/property/760001'), false);
});

function isPropertyHashRouteWith(hash) {
  const sandbox = loadPageFunctions(['isPropertyHashRoute'], {
    window: { location: { hash } },
  });
  return sandbox.isPropertyHashRoute();
}

test('isPropertyHashRoute accepts #/property/:id forms only', () => {
  assert.equal(isPropertyHashRouteWith('#/property/5956603'), true);
  assert.equal(isPropertyHashRouteWith('#/property/eauc_911826'), true);
  assert.equal(isPropertyHashRouteWith('#property/5956603'), true);
  assert.equal(isPropertyHashRouteWith('#/admin'), false);
  assert.equal(isPropertyHashRouteWith(''), false);
  assert.equal(isPropertyHashRouteWith('#/'), false);
});

test('DOMContentLoaded hides catalog immediately on property deep-link before loadProperties', () => {
  assert.match(
    html,
    /Property deep-link: hide homepage immediately[\s\S]*?isPropertyHashRoute\(\)[\s\S]*?kp-boot-pdp[\s\S]*?loadProperties\(\)/,
  );
});

test('closeAdminScreen lazy-loads catalog when properties were never fetched', () => {
  assert.match(
    html,
    /Catalog was skipped on admin deep-link boot[\s\S]*loadProperties\(\)/,
  );
});
