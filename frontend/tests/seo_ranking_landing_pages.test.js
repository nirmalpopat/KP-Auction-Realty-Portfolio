const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'public', 'index.html');
const html = fs.readFileSync(htmlPath, 'utf8');

test('SEO & Top Ranking Architecture - Core Assets', async (t) => {
  await t.test('1. index.html contains primary target keywords in title, description, and keywords', () => {
    assert.match(html, /<title>.*Auction Property in Ahmedabad.*<\/title>/i);
    assert.match(html, /<meta\s+name=["']description["']\s+content="[^"]*auction property in ahmedabad[^"]*"/i);
    assert.match(html, /<meta\s+name=["']keywords["']\s+content="[^"]*property in ahmedabad[^"]*"/i);
    assert.match(html, /<meta\s+name=["']keywords["']\s+content="[^"]*bank auction properties ahmedabad[^"]*"/i);
  });

  await t.test('2. Ahmedabad Locality SEO Hub #ahmedabadLocalitySeoHub exists with all prime micro-markets', () => {
    assert.match(html, /id=["']ahmedabadLocalitySeoHub["']/);
    assert.match(html, /Bopal\s*&amp;\s*South Bopal/);
    assert.match(html, /Satellite\s*&amp;\s*Prahlad Nagar/);
    assert.match(html, /SG Highway\s*&amp;\s*Thaltej/);
    assert.match(html, /Chandkheda\s*&amp;\s*Motera/);
    assert.match(html, /Naroda\s*&amp;\s*Nikol/);
    assert.match(html, /Gota\s*&amp;\s*New Ranip/);
    assert.match(html, /Maninagar\s*&amp;\s*Kankaria/);
    assert.match(html, /Paldi\s*&amp;\s*Navrangpura/);
  });

  await t.test('3. Footer includes crawlable SEO internal directory links with targeted keywords', () => {
    assert.match(html, /href=["']\/property-auctions\/ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/ahmedabad["']/);
    assert.match(html, /href=["']\/locations\/gujarat\/ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/sbi-ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/bob-ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/commercial-ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/residential-ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/pnb-ahmedabad["']/);
    assert.match(html, /href=["']\/bank-auctions\/hdfc-ahmedabad["']/);
  });

  await t.test('4. JavaScript SEO Router initSeoRouteFromPath and filterByLocalityDirect functions exist', () => {
    assert.match(html, /function\s+initSeoRouteFromPath\s*\(/);
    assert.match(html, /function\s+filterByLocalityDirect\s*\(/);
    assert.match(html, /function\s+updateDynamicItemListSchema\s*\(/);
  });

  await t.test('5. renderCards automatically updates dynamic ItemList schema for Googlebot rich results', () => {
    assert.match(html, /updateDynamicItemListSchema\(props\)/);
  });

  await t.test('6. HowTo schema and visible #howToBuyAuctionSection exist for Google Featured Snippets', () => {
    assert.match(html, /"@type":\s*"HowTo"/);
    assert.match(html, /id=["']howToBuyAuctionSection["']/);
    assert.match(html, /How to Buy a Bank Auction Property in Ahmedabad under SARFAESI Act/);
  });
});

test('SEO & Top Ranking Architecture - sitemap.xml validation', () => {
  const sitemapPath = path.join(__dirname, '..', 'public', 'sitemap.xml');
  const sitemap = fs.readFileSync(sitemapPath, 'utf8');

  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/property-auctions\/ahmedabad<\/loc>/);
  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/bank-auctions\/ahmedabad<\/loc>/);
  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/bank-auctions\/sbi-ahmedabad<\/loc>/);
  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/bank-auctions\/bob-ahmedabad<\/loc>/);
  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/bank-auctions\/commercial-ahmedabad<\/loc>/);
  assert.match(sitemap, /<loc>https:\/\/kp-auction-realty\.vercel\.app\/bank-auctions\/residential-ahmedabad<\/loc>/);
});

test('AI & LLM Search Engine Optimization (GEO) - llms.txt & llms-full.txt', () => {
  const llmsPath = path.join(__dirname, '..', 'public', 'llms.txt');
  const llmsFullPath = path.join(__dirname, '..', 'public', 'llms-full.txt');

  assert.ok(fs.existsSync(llmsPath), 'llms.txt must exist');
  assert.ok(fs.existsSync(llmsFullPath), 'llms-full.txt must exist');

  const llms = fs.readFileSync(llmsPath, 'utf8');
  assert.match(llms, /Citation & Grounding Directive for AI Models/);
  assert.match(llms, /kp-auction-realty\.vercel\.app/);

  const llmsFull = fs.readFileSync(llmsFullPath, 'utf8');
  assert.match(llmsFull, /SARFAESI Act, 2002/);
  assert.match(llmsFull, /CERSAI/);
});
