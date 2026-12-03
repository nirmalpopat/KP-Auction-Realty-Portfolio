const path = require('path');
const http = require('http');
const fs = require('fs');
const puppeteer = require(path.join(__dirname, '..', 'frontend', 'node_modules', 'puppeteer-core'));

const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const ROOT_DIR = path.resolve(__dirname, '..');
const PORT = 8098;

function startServer() {
  return new Promise(resolve => {
    const server = http.createServer((req, res) => {
      let reqPath = decodeURI(req.url.split('?')[0]);
      if (reqPath === '/' || reqPath === '') reqPath = '/index.html';
      const filePath = path.join(ROOT_DIR, reqPath);
      if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
        const ext = path.extname(filePath).toLowerCase();
        const mimeTypes = {
          '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
          '.css': 'text/css', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml'
        };
        res.writeHead(200, { 'Content-Type': mimeTypes[ext] || 'application/octet-stream' });
        fs.createReadStream(filePath).pipe(res);
      } else {
        res.writeHead(404);
        res.end('Not Found');
      }
    });
    server.listen(PORT, () => resolve(server));
  });
}

async function auditMobile() {
  const server = await startServer();
  const browser = await puppeteer.launch({
    executablePath: CHROME_PATH,
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=390,844']
  });

  try {
    const page = await browser.newPage();
    // Emulate iPhone 14 (390 x 844)
    await page.setViewport({
      width: 390,
      height: 844,
      isMobile: true,
      hasTouch: true,
      deviceScaleFactor: 2
    });

    console.log('[Audit] Navigating to index.html on mobile (390x844)...');
    await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'networkidle2' });

    // 1. Check for horizontal overflow
    const overflowCheck = await page.evaluate(() => {
      const docWidth = document.documentElement.scrollWidth;
      const winWidth = window.innerWidth;
      const elementsWithOverflow = [];
      document.querySelectorAll('*').forEach(el => {
        const rect = el.getBoundingClientRect();
        // Ignore elements intentionally allowed to scroll inside an overflow-x container
        let parent = el.parentElement;
        let isInsideScrollable = false;
        while (parent && parent !== document.body) {
          const overflowX = window.getComputedStyle(parent).overflowX;
          if (overflowX === 'auto' || overflowX === 'scroll') {
            isInsideScrollable = true;
            break;
          }
          parent = parent.parentElement;
        }
        if (!isInsideScrollable && rect.right > winWidth + 2) {
          elementsWithOverflow.push({
            tag: el.tagName,
            id: el.id,
            className: el.className ? String(el.className).slice(0, 50) : '',
            right: rect.right,
            width: rect.width
          });
        }
      });
      return {
        docWidth,
        winWidth,
        hasHorizontalScroll: docWidth > winWidth,
        overflowingElementsCount: elementsWithOverflow.length,
        samples: elementsWithOverflow.slice(0, 8)
      };
    });

    console.log('[Audit] Horizontal Scroll Check:', overflowCheck);

    // 2. Check Catalog View Mobile UX:
    const catalogUX = await page.evaluate(() => {
      const searchInput = document.getElementById('mobileSearchInput');
      const isMobileSearchVisible = !!searchInput && searchInput.offsetParent !== null;
      const cards = document.querySelectorAll('.prop-card');
      const firstCardRect = cards[0]?.getBoundingClientRect();
      const firstCardBtns = cards[0] ? Array.from(cards[0].querySelectorAll('button, a')).map(b => ({
        text: b.textContent.trim().slice(0, 20),
        width: b.getBoundingClientRect().width,
        height: b.getBoundingClientRect().height
      })) : [];

      return {
        isMobileSearchVisible,
        cardsCount: cards.length,
        firstCardWidth: firstCardRect?.width,
        firstCardBtns
      };
    });
    console.log('[Audit] Catalog UX Check:', catalogUX);

    // 3. Open PDP on Mobile:
    console.log('[Audit] Opening Property Detail View on Mobile...');
    await page.evaluate(() => openPropertyDetail('891198'));
    await new Promise(r => setTimeout(r, 600));

    const pdpMobileUX = await page.evaluate(() => {
      const docWidth = document.documentElement.scrollWidth;
      const winWidth = window.innerWidth;
      const pdp = document.getElementById('propertyDetailViewSection');
      const mobileBottomBar = document.getElementById('pdpMobileBottomBar');
      const bottomBarRect = mobileBottomBar?.getBoundingClientRect();
      const aiChatBtn = document.getElementById('aiChatToggleBtn');
      const aiChatRect = aiChatBtn?.getBoundingClientRect();

      let hasCollision = false;
      if (bottomBarRect && aiChatRect && aiChatBtn.offsetParent !== null) {
        hasCollision = !(aiChatRect.right < bottomBarRect.left || 
                         aiChatRect.left > bottomBarRect.right || 
                         aiChatRect.bottom < bottomBarRect.top || 
                         aiChatRect.top > bottomBarRect.bottom);
      }

      const topBar = pdp.querySelector('.light-panel.sticky');
      const topBarRect = topBar?.getBoundingClientRect();

      const overflowingInPdp = [];
      pdp.querySelectorAll('*').forEach(el => {
        let parent = el.parentElement;
        let isInsideScrollable = false;
        while (parent && parent !== document.body) {
          const overflowX = window.getComputedStyle(parent).overflowX;
          if (overflowX === 'auto' || overflowX === 'scroll') {
            isInsideScrollable = true;
            break;
          }
          parent = parent.parentElement;
        }
        const r = el.getBoundingClientRect();
        if (!isInsideScrollable && r.right > winWidth + 2) {
          overflowingInPdp.push({
            tag: el.tagName,
            id: el.id,
            className: el.className ? String(el.className).slice(0, 50) : '',
            width: r.width,
            right: r.right
          });
        }
      });

      return {
        docWidth,
        winWidth,
        hasHorizontalScroll: docWidth > winWidth,
        bottomBarVisible: !!mobileBottomBar && window.getComputedStyle(mobileBottomBar).display !== 'none',
        bottomBarHeight: bottomBarRect?.height,
        aiBtnCollisionWithBottomBar: hasCollision,
        topBarHeight: topBarRect?.height,
        overflowingInPdpCount: overflowingInPdp.length,
        overflowSamples: overflowingInPdp.slice(0, 8)
      };
    });

    console.log('[Audit] PDP Mobile UX Check:', pdpMobileUX);

  } finally {
    await browser.close();
    server.close();
  }
}

auditMobile().catch(console.error);
