const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const { loadPageFunctions } = require('./load_page_functions');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');
const indexHtmlContent = fs.readFileSync(INDEX_HTML, 'utf8');

test('Mobile scroll: index.html has -webkit-overflow-scrolling and overflow containment', () => {
  assert.ok(indexHtmlContent.includes('-webkit-overflow-scrolling: touch'), 'Must include -webkit-overflow-scrolling: touch for smooth mobile momentum scrolling');
  assert.ok(indexHtmlContent.includes('overflow-x: clip'), 'Must include overflow-x: clip to prevent horizontal scroll hijacking');
});

test('Mobile scroll: #scrollSentinel is placed at the top of #infiniteScrollContainer', () => {
  const sentinelIdx = indexHtmlContent.indexOf('id="scrollSentinel"');
  const loadMoreBtnIdx = indexHtmlContent.indexOf('id="loadMoreBtn"');
  const faqIdx = indexHtmlContent.indexOf('id="faqSection"');

  assert.ok(sentinelIdx !== -1, '#scrollSentinel must exist in index.html');
  assert.ok(loadMoreBtnIdx !== -1, '#loadMoreBtn must exist in index.html');
  assert.ok(faqIdx !== -1, '#faqSection must exist in index.html');

  assert.ok(sentinelIdx < loadMoreBtnIdx, '#scrollSentinel must appear BEFORE #loadMoreBtn so auto-scroll triggers before manual button');
  assert.ok(sentinelIdx < faqIdx, '#scrollSentinel must appear BEFORE #faqSection so auto-scroll triggers above FAQ');
});

test('Mobile scroll: handleWindowScrollLazy triggers loadNextServerPage when sentinel is near viewport', () => {
  let loadNextCalled = 0;
  const mockSentinel = {
    getBoundingClientRect: () => ({ top: 900 }) // 900 <= 800 + 850 (1650) -> triggers!
  };

  const mockDom = {
    getElementById: (id) => {
      if (id === 'scrollSentinel') return mockSentinel;
      if (id === 'catalogViewSection') return { classList: { contains: () => false } };
      if (id === 'infiniteScrollContainer') return { classList: { contains: () => false } };
      return null;
    }
  };

  const sandbox = loadPageFunctions(['handleWindowScrollLazy'], {
    document: mockDom,
    window: { innerHeight: 800, scrollY: 100 },
    serverPagination: { isLoading: false, hasMore: true, page: 1, totalPages: 5 },
    currentDetailProp: null,
    loadNextServerPage: () => { loadNextCalled += 1; }
  });

  sandbox.handleWindowScrollLazy();
  assert.strictEqual(loadNextCalled, 1, 'Should trigger loadNextServerPage when sentinel is within 850px of viewport bottom');
});

test('Mobile scroll: handleWindowScrollLazy does NOT trigger if serverPagination.isLoading is true', () => {
  let loadNextCalled = 0;
  const mockSentinel = {
    getBoundingClientRect: () => ({ top: 400 })
  };

  const mockDom = {
    getElementById: (id) => {
      if (id === 'scrollSentinel') return mockSentinel;
      if (id === 'catalogViewSection') return { classList: { contains: () => false } };
      if (id === 'infiniteScrollContainer') return { classList: { contains: () => false } };
      return null;
    }
  };

  const sandbox = loadPageFunctions(['handleWindowScrollLazy'], {
    document: mockDom,
    window: { innerHeight: 800, scrollY: 100 },
    serverPagination: { isLoading: true, hasMore: true, page: 1, totalPages: 5 },
    currentDetailProp: null,
    loadNextServerPage: () => { loadNextCalled += 1; }
  });

  sandbox.handleWindowScrollLazy();
  assert.strictEqual(loadNextCalled, 0, 'Should not trigger loadNextServerPage when already loading');
});

test('Mobile scroll: handleWindowScrollLazy does NOT trigger if serverPagination.hasMore is false', () => {
  let loadNextCalled = 0;
  const mockSentinel = {
    getBoundingClientRect: () => ({ top: 400 })
  };

  const mockDom = {
    getElementById: (id) => {
      if (id === 'scrollSentinel') return mockSentinel;
      if (id === 'catalogViewSection') return { classList: { contains: () => false } };
      if (id === 'infiniteScrollContainer') return { classList: { contains: () => false } };
      return null;
    }
  };

  const sandbox = loadPageFunctions(['handleWindowScrollLazy'], {
    document: mockDom,
    window: { innerHeight: 800, scrollY: 100 },
    serverPagination: { isLoading: false, hasMore: false, page: 5, totalPages: 5 },
    currentDetailProp: null,
    loadNextServerPage: () => { loadNextCalled += 1; }
  });

  sandbox.handleWindowScrollLazy();
  assert.strictEqual(loadNextCalled, 0, 'Should not trigger loadNextServerPage when all pages are already loaded');
});

test('Mobile scroll: initLazyScrollObserver attaches touchmove event alongside scroll for mobile gestures', () => {
  const events = [];
  let observed = null;

  const mockSentinel = { id: 'scrollSentinel' };
  const mockDom = {
    getElementById: (id) => (id === 'scrollSentinel' ? mockSentinel : null)
  };

  const mockObserverInstance = {
    observe: (el) => { observed = el; },
    disconnect: () => {}
  };

  function MockObserver(cb, opts) {
    assert.ok(opts.rootMargin.includes('850px'), 'rootMargin must include 850px buffer');
    return mockObserverInstance;
  }

  const sandbox = loadPageFunctions(['initLazyScrollObserver', 'throttledWindowScrollLazy', 'handleWindowScrollLazy'], {
    document: mockDom,
    IntersectionObserver: MockObserver,
    window: {
      IntersectionObserver: MockObserver,
      addEventListener: (type) => events.push(type),
      removeEventListener: () => {}
    },
    scrollSentinelObserver: null,
    serverPagination: { isLoading: false, hasMore: true }
  });

  sandbox.initLazyScrollObserver();
  assert.strictEqual(observed, mockSentinel, 'Observer should observe scrollSentinel');
  assert.ok(events.includes('scroll'), 'Should attach scroll event listener');
  assert.ok(events.includes('touchmove'), 'Should attach touchmove event listener for mobile finger scrolling');
});
