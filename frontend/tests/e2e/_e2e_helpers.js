// Shared Puppeteer E2E setup (chat XSS, admin deep-link routing, etc.)
const fs = require('fs');

const BASE_URL = (process.env.E2E_BASE_URL || '').replace(/\/$/, '');

const CHROME_PATH = [
  process.env.CHROME_PATH,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium-browser',
  '/usr/bin/chromium',
].find(p => p && fs.existsSync(p));

let puppeteer = null;
try {
  puppeteer = require('puppeteer-core');
} catch (e) {
  puppeteer = null;
}

function e2eSkipReason() {
  if (!BASE_URL) return 'set E2E_BASE_URL to run browser tests';
  if (!CHROME_PATH) return 'Chrome not found (set CHROME_PATH)';
  if (!puppeteer) return 'puppeteer-core not installed (npm ci --prefix frontend)';
  return false;
}

const CHROME_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36';

async function launchBrowser(extraArgs = []) {
  const launchOptions = {
    executablePath: CHROME_PATH,
    headless: 'new',
    timeout: 60000,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-gpu',
      '--disable-dev-shm-usage',
      '--disable-crash-reporter',
      '--disable-breakpad',
      '--no-default-browser-check',
      '--no-first-run',
      '--disable-background-networking',
      '--disable-default-apps',
      '--disable-extensions',
      '--disable-sync',
      `--user-agent=${CHROME_UA}`,
      ...extraArgs,
    ],
  };

  try {
    return await puppeteer.launch(launchOptions);
  } catch (err) {
    // Retry once on transient cold-start race in CI runners
    await new Promise(r => setTimeout(r, 1500));
    return await puppeteer.launch(launchOptions);
  }
}

async function safeCloseBrowser(browser) {
  if (!browser) return;
  try {
    const pages = await browser.pages().catch(() => []);
    await Promise.all(pages.map(p => p.close().catch(() => {})));
    await browser.close();
  } catch (e) {
    // Gracefully handle Windows EPERM unlink on temp crashpad files
  }
}

/** Track catalog API calls (the boot flash bug fired these on #/admin). */
function trackCatalogApiRequests(page) {
  const urls = [];
  const handler = req => {
    const u = req.url();
    if (/\/api\/v1\/properties\b/.test(u) || /\/api\/properties\b/.test(u)) {
      urls.push(u);
    }
  };
  page.on('request', handler);
  return {
    urls,
    detach() {
      page.off('request', handler);
    },
  };
}

async function fetchAdminSessionViaPage(page, baseUrl = BASE_URL) {
  await page.goto(`${baseUrl}/`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  const session = await page.evaluate(async () => {
    const res = await fetch('/api/v1/auth/admin-login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mobile: '9999999999', password: 'Kp@11111' }),
    });
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'admin-login failed');
    return { token: data.token, user: data.user };
  });
  if (!session.user.isAdmin && session.user.role !== 'ADMIN') {
    throw new Error('fetchAdminSessionViaPage: user is not admin');
  }
  return session;
}

/** Inject admin auth before the next navigation so initAuthSession sees it on first paint. */
async function installAdminSessionOnNewDocument(page, session) {
  await page.evaluateOnNewDocument((token, userJson) => {
    localStorage.setItem('kp_auth_token', token);
    localStorage.setItem('kp_auth_user', userJson);
  }, session.token, JSON.stringify(session.user));
}

async function seedAdminSession(page, baseUrl = BASE_URL) {
  const session = await fetchAdminSessionViaPage(page, baseUrl);
  await installAdminSessionOnNewDocument(page, session);
  return session;
}

async function readAdminBootUiState(page) {
  return page.evaluate(() => {
    const admin = document.getElementById('adminPortalScreenSection');
    const catalog = document.getElementById('catalogViewSection');
    const gate = document.getElementById('adminScreenLoginGate');
    const workspace = document.getElementById('adminScreenDashboardWorkspace');
    return {
      hash: window.location.hash,
      kpBootAdmin: document.documentElement.classList.contains('kp-boot-admin'),
      adminHidden: admin ? admin.classList.contains('hidden') : null,
      catalogHidden: catalog ? catalog.classList.contains('hidden') : null,
      gateHidden: gate ? gate.classList.contains('hidden') : null,
      workspaceHidden: workspace ? workspace.classList.contains('hidden') : null,
    };
  });
}

module.exports = {
  BASE_URL,
  CHROME_PATH,
  e2eSkipReason,
  launchBrowser,
  safeCloseBrowser,
  trackCatalogApiRequests,
  fetchAdminSessionViaPage,
  installAdminSessionOnNewDocument,
  seedAdminSession,
  readAdminBootUiState,
};
