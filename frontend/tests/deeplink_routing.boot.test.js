// Deep-link / SPA boot guards: #/admin, #admin, /admin-portal, #/property/:id
// Catches homepage-catalog flash regressions (TC-ADM-010, TC-PDP-010..014).
// node --test frontend/tests/deeplink_routing.boot.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');
const html = fs.readFileSync(INDEX_HTML, 'utf8');

function withLoc(hash, pathname = '/') {
  return {
    window: { location: { hash, pathname } },
  };
}

function call(name, hash, pathname = '/') {
  const sandbox = loadPageFunctions(
    ['isAdminHashRoute', 'isAdminPortalPath', 'isAdminBootRoute', 'isPropertyHashRoute'],
    withLoc(hash, pathname),
  );
  return sandbox[name]();
}

test('early head boot script sets kp-boot-admin for hash and /admin-portal', () => {
  assert.match(html, /kp-boot-admin/);
  assert.match(html, /location\.pathname\.indexOf\('\/admin-portal'\)/);
  assert.match(
    html,
    /h === '#\/admin' \|\| h === '#admin' \|\| location\.pathname\.indexOf\('\/admin-portal'\)/,
  );
});

test('early head boot script sets kp-boot-pdp for property hashes', () => {
  assert.match(html, /kp-boot-pdp/);
  assert.match(html, /\^#\\\/\?property\\\/\[a-zA-Z0-9_\\\-\]\+/);
  assert.match(html, /html\.kp-boot-pdp #catalogViewSection/);
  assert.match(html, /html\.kp-boot-pdp #propertyDetailViewSection/);
});

test('isAdminHashRoute accepts #/admin and #admin only', () => {
  assert.equal(call('isAdminHashRoute', '#/admin'), true);
  assert.equal(call('isAdminHashRoute', '#/admin/'), true);
  assert.equal(call('isAdminHashRoute', '#admin'), true);
  assert.equal(call('isAdminHashRoute', '#/property/1'), false);
  assert.equal(call('isAdminHashRoute', ''), false);
});

test('isAdminPortalPath detects /admin-portal path variants', () => {
  assert.equal(call('isAdminPortalPath', '', '/admin-portal'), true);
  assert.equal(call('isAdminPortalPath', '', '/admin-portal/'), true);
  assert.equal(call('isAdminPortalPath', '#/admin', '/'), false);
  assert.equal(call('isAdminPortalPath', '', '/properties'), false);
});

test('isAdminBootRoute covers hash OR /admin-portal', () => {
  assert.equal(call('isAdminBootRoute', '#/admin', '/'), true);
  assert.equal(call('isAdminBootRoute', '#admin', '/'), true);
  assert.equal(call('isAdminBootRoute', '', '/admin-portal'), true);
  assert.equal(call('isAdminBootRoute', '#/property/5956603', '/'), false);
  assert.equal(call('isAdminBootRoute', '', '/'), false);
});

test('isPropertyHashRoute accepts property deep-link forms only', () => {
  assert.equal(call('isPropertyHashRoute', '#/property/5956603'), true);
  assert.equal(call('isPropertyHashRoute', '#/property/eauc_911826'), true);
  assert.equal(call('isPropertyHashRoute', '#property/5956603'), true);
  assert.equal(call('isPropertyHashRoute', '#/admin'), false);
  assert.equal(call('isPropertyHashRoute', '#/property/'), false);
  assert.equal(call('isPropertyHashRoute', ''), false);
});

test('DOMContentLoaded admin boot uses isAdminBootRoute and skips loadProperties', () => {
  assert.match(
    html,
    /Admin deep-link \/admin-portal: skip catalog boot[\s\S]*?isAdminBootRoute\(\)[\s\S]*?return;\s*\}/,
  );
  assert.match(
    html,
    /isAdminBootRoute\(\)[\s\S]*?kp-boot-admin[\s\S]*?return;[\s\S]*?isPropertyHashRoute\(\)[\s\S]*?loadProperties\(\)/,
  );
});

test('DOMContentLoaded property boot hides catalog before loadProperties', () => {
  assert.match(
    html,
    /Property deep-link: hide homepage immediately[\s\S]*?isPropertyHashRoute\(\)[\s\S]*?kp-boot-pdp[\s\S]*?loadProperties\(\)/,
  );
});

test('openPropertyDetail hides catalog before clearing kp-boot-pdp', () => {
  // Prevents a one-frame homepage flash when the CSS boot class is removed.
  assert.match(
    html,
    /catalogSec\.classList\.add\('hidden'\)[\s\S]{0,800}?clearPdpBootGuard\(\)/,
  );
});

test('missing property deep-link restores catalog and clears boot guard', () => {
  assert.match(
    html,
    /Deep-link target missing[\s\S]*?catalogSecMiss\.classList\.remove\('hidden'\)[\s\S]*?clearPdpBootGuard\(\)/,
  );
});

test('handleHashChange routes admin before property and clears PDP boot on leave', () => {
  assert.match(
    html,
    /function handleHashChange\(\)[\s\S]*isAdminHashRoute\(\)[\s\S]*clearPdpBootGuard\(\)[\s\S]*openAdminScreen\(false\)/,
  );
  assert.match(
    html,
    /function handleHashChange\(\)[\s\S]*#\\\/\?property[\s\S]*openPropertyDetail/,
  );
  assert.match(
    html,
    /function handleHashChange\(\)[\s\S]*else \{\s*clearPdpBootGuard\(\);[\s\S]*closePropertyDetail\(false\)/,
  );
});

test('enforceMandatoryLoginGate uses isAdminBootRoute not hard-coded #/admin only', () => {
  assert.match(html, /function enforceMandatoryLoginGate\(\)[\s\S]*isAdminBootRoute\(\)/);
  assert.doesNotMatch(
    html,
    /function enforceMandatoryLoginGate\(\)[\s\S]{0,200}hash === '#\/admin'/,
  );
});

test('auth DOMContentLoaded opens admin via isAdminBootRoute', () => {
  assert.match(
    html,
    /initAuthSession\(\);[\s\S]*isAdminBootRoute\(\)[\s\S]*openAdminScreen\(false\)/,
  );
});

test('loadProperties skips catalog pagination query and map pins on property deep-link', () => {
  assert.match(
    html,
    /async function loadProperties[\s\S]*?isPropertyHashRoute\(\)[\s\S]*?handleHashChange\(\);\s*return;\s*\}[\s\S]*?applyFiltersAndSort/,
  );
});

test('closePropertyDetail lazy-loads catalog when returning if catalog was skipped', () => {
  assert.match(
    html,
    /function closePropertyDetail[\s\S]*?!catalogLoadedOnce[\s\S]*?applyFiltersAndSort\(true\)/,
  );
});

