// Unit tests for KPShield anti-scraping, bot verification, copy protection, and DevTools blocking.
// node --test frontend/tests/security_shield.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('path');
const fs = require('fs');

const SHIELD_PATH = path.join(__dirname, '..', 'public', 'kp_shield.js');
const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');
const shieldCode = fs.readFileSync(SHIELD_PATH, 'utf8');
const indexHtml = fs.readFileSync(INDEX_HTML, 'utf8');

// Load KPShield in Node environment
const KPShield = require(SHIELD_PATH);

test('KPShield exports required security functions', () => {
  assert.equal(typeof KPShield.generateNonce, 'function');
  assert.equal(typeof KPShield.computeSignature, 'function');
  assert.equal(typeof KPShield.isHumanVerified, 'function');
  assert.equal(typeof KPShield.setHumanVerified, 'function');
  assert.equal(typeof KPShield.checkBotSignatures, 'function');
  assert.equal(typeof KPShield.promptBotVerification, 'function');
  assert.equal(typeof KPShield.ensurePropertyBotProtection, 'function');
  assert.equal(typeof KPShield.installDeterrents, 'function');
});

test('index.html contains bot verification modal and veil markup', () => {
  assert.match(indexHtml, /id="kpBotVerificationModal"/);
  assert.match(indexHtml, /id="kpSliderContainer"/);
  assert.match(indexHtml, /id="kpSliderThumb"/);
  assert.match(indexHtml, /id="kpPropertySecurityVeil"/);
  assert.match(indexHtml, /id="kpDevToolsProtectionShield"/);
});

test('index.html contains copy and inspect CSS protections', () => {
  assert.match(indexHtml, /user-select:\s*none\s*!important/);
  assert.match(indexHtml, /-webkit-user-drag:\s*none\s*!important/);
  assert.match(indexHtml, /@media print/);
});

test('openPropertyDetail invokes ensurePropertyBotProtection', () => {
  assert.match(indexHtml, /KPShield\.ensurePropertyBotProtection\(p\.auctionId\)/);
});

test('closePropertyDetail dismisses bot verification modal', () => {
  assert.match(indexHtml, /KPShield\.dismissBotVerification\(\)/);
});

test('bot signatures detector detects webdriver flag', () => {
  // Simulate browser environment with navigator.webdriver
  const originalNav = global.navigator;
  const originalWindow = global.window;
  try {
    global.window = {};
    global.navigator = { webdriver: true, languages: ['en-US'] };
    const res = KPShield.checkBotSignatures();
    assert.equal(res.isBot, true);
    assert.match(res.reason, /navigator\.webdriver=true/);
  } finally {
    global.navigator = originalNav;
    global.window = originalWindow;
  }
});

test('bot signatures detector detects selenium cdc flag', () => {
  const originalNav = global.navigator;
  const originalWindow = global.window;
  try {
    global.window = { cdc_adoQpoasnfa76pfcZLmcfl_: true };
    global.navigator = { webdriver: false, languages: ['en-US'] };
    const res = KPShield.checkBotSignatures();
    assert.equal(res.isBot, true);
    assert.match(res.reason, /selenium_cdc_detected/);
  } finally {
    global.navigator = originalNav;
    global.window = originalWindow;
  }
});

test('human verification state manages session storage', () => {
  const mockStorage = {};
  const originalSession = global.sessionStorage;
  const originalWindow = global.window;
  try {
    global.window = {};
    global.sessionStorage = {
      getItem: (k) => mockStorage[k] || null,
      setItem: (k, v) => { mockStorage[k] = String(v); },
      removeItem: (k) => { delete mockStorage[k]; },
    };

    assert.equal(KPShield.isHumanVerified(), false);
    KPShield.setHumanVerified(true);
    assert.equal(KPShield.isHumanVerified(), true);
    assert.equal(mockStorage.kp_shield_human_verified, 'true');

    KPShield.setHumanVerified(false);
    assert.equal(KPShield.isHumanVerified(), false);
    assert.equal(mockStorage.kp_shield_human_verified, undefined);
  } finally {
    global.sessionStorage = originalSession;
    global.window = originalWindow;
  }
});

test('admin user can use adminBypass to pass verification', () => {
  const mockStorage = {};
  const originalSession = global.sessionStorage;
  const originalWindow = global.window;
  try {
    global.sessionStorage = {
      getItem: (k) => mockStorage[k] || null,
      setItem: (k, v) => { mockStorage[k] = String(v); },
      removeItem: (k) => { delete mockStorage[k]; },
    };
    global.window = {
      isAdminUser: () => true,
    };
    assert.equal(KPShield.isHumanVerified(), false);
    KPShield.adminBypass();
    assert.equal(KPShield.isHumanVerified(), true);
  } finally {
    global.sessionStorage = originalSession;
    global.window = originalWindow;
  }
});

test('test mode bypass passes verification', () => {
  const originalWindow = global.window;
  try {
    global.window = {
      __KP_TEST_MODE__: true,
    };
    assert.equal(KPShield.isHumanVerified(), true);
  } finally {
    global.window = originalWindow;
  }
});

test('isLocalEnvironment detects local development hosts correctly', () => {
  const originalWindow = global.window;
  try {
    // Localhost
    global.window = { location: { hostname: 'localhost', protocol: 'http:' } };
    assert.equal(KPShield.isLocalEnvironment(), true);

    // 127.0.0.1
    global.window = { location: { hostname: '127.0.0.1', protocol: 'http:' } };
    assert.equal(KPShield.isLocalEnvironment(), true);

    // [::1] IPv6
    global.window = { location: { hostname: '[::1]', protocol: 'http:' } };
    assert.equal(KPShield.isLocalEnvironment(), true);

    // LAN IP (e.g. 192.168.1.100)
    global.window = { location: { hostname: '192.168.1.50', protocol: 'http:' } };
    assert.equal(KPShield.isLocalEnvironment(), true);

    // Production domain must NOT be local
    global.window = { location: { hostname: 'kp-auction-realty.vercel.app', protocol: 'https:' } };
    assert.equal(KPShield.isLocalEnvironment(), false);

    // Custom domain must NOT be local
    global.window = { location: { hostname: 'kpauctionrealty.com', protocol: 'https:' } };
    assert.equal(KPShield.isLocalEnvironment(), false);
  } finally {
    global.window = originalWindow;
  }
});

test('index.html contains is-local-env CSS overrides to allow text selection in local', () => {
  const freshIndexHtml = fs.readFileSync(INDEX_HTML, 'utf8');
  assert.match(freshIndexHtml, /html\.is-local-env[\s\S]*?user-select:\s*text\s*!important/);
  assert.match(freshIndexHtml, /document\.documentElement\.classList\.add\('is-local-env'\)/);
});
