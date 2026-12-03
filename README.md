# 🏦 KP Auction Realty (BankAuction.AI)

> **Institutional SARFAESI & DRT Bank Auction Intelligence Platform**  
> *Live Production Deployment*: [kp-auction-realty.vercel.app](https://kp-auction-realty.vercel.app/)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Django REST Framework](https://img.shields.io/badge/DRF-API-red?style=for-the-badge)
![Vercel Edge](https://img.shields.io/badge/Vercel-Serverless%20Edge-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Security Shield](https://img.shields.io/badge/Security-AES--GCM%20%2B%20HMAC-gold?style=for-the-badge)
![SSO & Auth](https://img.shields.io/badge/Auth-SSO%20%2B%20RBAC-blue?style=for-the-badge)
![LLM Ready](https://img.shields.io/badge/AI%20Search-LLMs.txt%20%2B%20GEO-purple?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-261%20Passed-emerald?style=for-the-badge)

---

## 🌟 Executive Overview

**KP Auction Realty** is an institutional-grade distressed real estate intelligence platform designed to aggregate, audit, and analyze bank-foreclosed properties across Ahmedabad and Gandhinagar, Gujarat. Under the statutory provisions of the **SARFAESI Act, 2002** and **DRT (Debt Recovery Tribunal)** guidelines, institutional lenders auction prime residential, commercial, and industrial properties at **15% to 40% below circle rates**.

KP Auction Realty bridges the information asymmetry in public bank e-auctions by providing institutional due diligence: CERSAI charge verification, physical vs symbolic possession classification, legal court encumbrance audits, official statutory notice PDFs, cadastral GIS plans, and interactive 360° surveyor ground photography.

---

## 🔐 Enterprise SSO, Authentication & Security Architecture

The platform incorporates bank-grade security protocols, anti-scraping runtime shields, and modern authentication workflows:

```
[ Client Browser / PWA ]
          │
          ├── 1. Cryptographic Handshake (HMAC-SHA256 Request Signing)
          ├── 2. Nonce & 120s Timestamp Drift Protection
          ▼
[ KP Security Shield Middleware ] ─── Validates Signature & Replay Attacks
          │
          ├── Role-Based Access Control (RBAC) Check
          ├── Token Validation (Bearer SSO / Secure Session)
          ▼
[ Django REST Framework Protected Endpoints ]
          │
          ▼
[ AES-GCM Encrypted Payload Response ] ─── Decrypted at Runtime by Client
```

### 1. Single Sign-On (SSO) & Multi-Tier Authentication
- **Bearer Token SSO Governance**: Secure token lifecycle management utilizing stateless cryptographic headers (`Authorization: Bearer <token>` and `X-Auth-Token`) validated across edge lambdas and backend microservices.
- **Dual-Mode Authentication**:
  - **Investor / Bidder Portal**: Passwordless OTP mobile authentication for accredited investors and retail homebuyers.
  - **Administrative Operations SSO**: Multi-factor administrative login gate securing management dashboards, scraper control, and manual due diligence override tooling.
- **Role-Based Access Control (RBAC)**:
  - `Public Investor`: Catalog exploration, preliminary financial viability, and property discovery.
  - `Verified Bidder`: Access to unredacted bank tender notices, recovery officer contact details, and EMD statutory instructions.
  - `Institutional Admin`: Scraper execution triggers, catalog deduplication, legal dossier audits, and system configuration.

### 2. KP Shield™ Anti-Tamper & Cryptographic Protection
- **HMAC-SHA256 Client-to-Server Signatures**: Every outbound API request is cryptographically signed at runtime in `kp_shield.js` using ephemeral nonces, normalized request paths, and millisecond timestamps.
- **AES-GCM Payload Encryption**: Protects proprietary institutional property dossiers against automated data harvesting and competitor bot scrapers by encrypting sensitive API responses over the wire.
- **Anti-Replay Verification**: Strict 120-second timestamp drift windows on the Django backend (`auctions/security_shield.py`) completely mitigate replay and spoofing attacks.
- **Zero Exposed Credentials**: Strict client-side sanitization ensures no administrative master keys, hardcoded bypass numbers, or test tokens exist in production scripts.

---

## 🤖 Generative Engine Optimization (GEO) & LLM-Ready Web Architecture

KP Auction Realty is engineered from the ground up for modern **AI Search Engines** (ChatGPT Search, Perplexity AI, Google Gemini, Microsoft Copilot, Claude) alongside traditional search crawlers:

```
                  ┌─── Microsoft Bingbot ──────► Bing Index ────► ChatGPT / Copilot
                  │
[ Web Crawlers ] ──┼─── Googlebot / Extended ───► Google Index ──► Google Search / Gemini
                  │
                  └─── GPTBot / PerplexityBot ──► Direct RAG ───► AI Answer Engines
                                                       │
                                        Reads: /llms.txt + Schema.org JSON-LD
```

### 1. Machine-Readable Knowledge Standard (`/llms.txt`)
- Exposes a standardized, machine-digestible Markdown index at [`/llms.txt`](https://kp-auction-realty.vercel.app/llms.txt) adhering to the emerging LLM web standard.
- Formats upcoming live bank auctions into tabular representations (Location, Bank, Reserve Price, EMD, Possession Status, Auction Date).
- Provides explicit statutory policies, office address, and direct lending bank EMD remittance guidelines so AI models cite accurate, hallucination-free facts.

### 2. Comprehensive AI Crawler Policies (`robots.txt`)
- Specifically authorizes leading generative search bots:
  - `GPTBot` (OpenAI training & retrieval)
  - `ChatGPT-User` (ChatGPT real-time browsing agent)
  - `PerplexityBot` (Perplexity AI real-time search engine)
  - `ClaudeBot` (Anthropic Claude search and retrieval)
  - `Google-Extended` (Google Gemini AI grounding)
  - `Bingbot` (Microsoft Bing index powering Copilot and ChatGPT)
- Restricts bot access to administrative endpoints while ensuring complete indexing of property catalogs and legal advisories.

### 3. Composite JSON-LD Structured Data Schema (`@graph`)
- **`WebSite` & SearchAction**: Deep search discovery integration for search engine Sitelinks search boxes.
- **`RealEstateAgent` Schema**: Institutional identity grounding with verified geo-coordinates (`23.0225, 72.5714`), registered Prahlad Nagar corporate office address, telephone numbers, and SARFAESI compliance metadata.
- **`FAQPage` Schema**: Pre-formatted, authoritative Question & Answer structures resolving top-intent user queries:
  - *"Where can I find verified bank auction properties in Ahmedabad?"*
  - *"Which banks conduct property auctions in Ahmedabad on KP Auction Realty?"*
  - *"How much discount can buyers get on bank auction properties?"*
  - *"Are bank auction properties legally safe to buy under SARFAESI?"*
  - *"How is EMD (Earnest Money Deposit) paid for bank auctions?"*
- **`BreadcrumbList` Schema**: Explicit hierarchy tree mapping (`Home > Gujarat Auctions > Bank Auction Properties in Ahmedabad`) enabling structured rich snippets in SERPs.

### 4. High-Intent Programmatic Routing & SEO
- Server-side routing configured in `vercel.json` and Django `urls.py` for high-volume localized keyword queries:
  - `/property-auctions/ahmedabad`
  - `/bank-auctions/ahmedabad`
  - `/bank-auctions/sbi-ahmedabad` (State Bank of India specific auctions)
  - `/bank-auctions/bob-ahmedabad` (Bank of Baroda specific auctions)
  - `/locations/gujarat/ahmedabad`
- Complete semantic HTML tables integrated on the homepage, allowing non-JavaScript crawlers and lightweight LLM headless browsers to extract listings directly.

---

## ⚡ Core Technical Features

| Feature | Technical Implementation | Purpose |
|---|---|---|
| **Automated Ingestion Pipeline** | Python scrapers (`daily_scraper.py`), BeautifulSoup4, resilient retry mechanisms, and rate-limiting. | Automatically captures and parses SARFAESI e-auction notices across SBI, Bank of Baroda, Capri Global, Bank of India, and DRT. |
| **Catalog Deduplication Engine** | Soundex, Jaro-Winkler, and asset address normalization algorithms (`catalog_dedup.py`). | Prevents duplicate listings when properties are re-auctioned with revised reserve prices across multiple bank portals. |
| **Cadastral GIS & Geospatial Maps** | Leaflet.js, OpenStreetMap raster layers, custom cadastral survey overlays, and Google Street View 360°. | Enables investors to virtually inspect physical road access, micro-market neighborhood boundaries, and surrounding developments. |
| **Grounded AI Due Diligence Advisor** | Context-aware NLP assistant (`ai_chat.py`) with Chain-of-Thought (CoT) reasoning. | Answers complex buyer queries regarding carpet area value, title litigation risks, circle rate arbitrage, and SARFAESI timelines. |
| **Cross-Platform Mobile Integration** | Progressive Web App (`manifest.json`, Service Workers) + Apache Capacitor ready. | Single responsive codebase deployable to Web, Android APK, and iOS Xcode targets without rewrites. |

---

## 🛠️ Technology Stack

- **Backend Framework**: Python 3.11 / Django 5.0+ / Django REST Framework (DRF)
- **Deployment & Edge Infrastructure**: Vercel Serverless Functions (`@vercel/python` WSGI gateway) + Vercel Global Edge CDN
- **Database & Storage**: Relational SQLite / PostgreSQL ORM with atomic transaction support and automated migrations
- **Frontend Core**: Vanilla Modern JavaScript (ES6+), HTML5 Semantic markup, Tailwind CSS 3.4, Lucide Icons
- **GIS & Mapping**: Leaflet.js 1.9+, OpenStreetMap tiles, 360° interactive street view embeds
- **Testing & Verification**: Django Automated Test Suite (261 comprehensive unit/integration test cases)
- **Search Verification**: Google Search Console Ownership Verified (`google708e980870698883.html`) + Microsoft Bing Webmaster Tools

---

## 📂 Project Architecture

```
bank-auction-realty/
├── api/
│   └── index.py                     # Vercel Serverless WSGI Handler (bridges edge to Django)
│
├── backend/
│   ├── manage.py                    # Django administration CLI
│   ├── db.sqlite3                   # Relational database with full SARFAESI property records
│   ├── bankauction_backend/
│   │   ├── settings.py              # Environment configuration, security headers, CORS
│   │   ├── urls.py                  # Root URL router, static proxy, and SEO endpoints
│   │   └── wsgi.py                  # WSGI application definition
│   └── auctions/
│       ├── models.py                # Normalized schema (Property, AuctionHistory, Bank)
│       ├── views.py                 # REST API endpoints, filter querysets, and paginators
│       ├── serializers.py           # Model serializers with hypermedia links
│       ├── security_shield.py       # AES-GCM encryption & HMAC-SHA256 signature verification
│       ├── ai_chat.py               # Grounded SARFAESI AI due diligence engine
│       ├── daily_scraper.py         # Multi-bank e-auction ingestion engine
│       ├── catalog_dedup.py         # Multi-portal deduplication algorithms
│       ├── tender_kit.py            # Automated tender kit & statutory notice generator
│       ├── instagram/               # Autonomous Instagram publishing & creative engine
│       │   ├── creative_generator.py# 4:5 Pillow single-image luxury ad renderer (Option 1)
│       │   ├── instagram_client.py  # Meta Graph API client & live permalink resolver
│       │   ├── caption_generator.py # Statutory SARFAESI notice & "Comment DEAL" CTA generator
│       │   └── webhook_view.py      # Automated comment replies & DM tender kit fulfillment
│       └── tests/                   # 261 automated unit and integration tests
│   ├── publish_batch_10.py          # Multi-post batch publishing script with deduplication
│   ├── verify_auction_poster.py     # 16-point automated visual & data quality auditor
│   └── generate_forever_token.py    # Never-expiring Meta Page Token exchange tool
│
├── frontend/
│   └── public/
│       ├── index.html               # Institutional portal (Light/Dark mode, GIS, FAQs, Schema)
│       ├── api_client.js            # Strongly typed JavaScript client SDK
│       ├── kp_shield.js             # Client-side cryptographic signature & decryption engine
│       ├── sitemap.xml              # Search engine XML sitemap (Google & Bing)
│       ├── robots.txt               # AI bot and web crawler traversal directives
│       ├── llms.txt                 # LLM machine-readable context standard file
│       ├── manifest.json            # PWA mobile installation manifest
│       ├── media/                   # Micro-market Cadastral survey plans and blueprints
│       └── notices/                 # Statutory proclamation notices and tender kits
│
├── vercel.json                      # Serverless routing, static caching, and rewrite policies
└── README.md                        # Platform documentation & portfolio overview
```

---

## 📸 Autonomous Instagram Deal Automation & Social Publishing Engine

The platform features a fully autonomous, production-grade social publishing engine that transforms real Django database property records into verified, branded Instagram single-image ad creatives published directly to **`@bankauctions_deals`** (*KP Auction Reality*).

```
[ Django Property DB ] ────────► [ Building Photo Engine ]
                                          │
                                          ▼
[ Option 1 KP Logo ] ──────────► [ Pillow Poster Renderer ] ──► (1080x1350 Ad)
                                          │
                                          ▼
                                 [ 16-Point Verifier Gate ] ──► (0 Bugs Guaranteed)
                                          │
                                          ▼
[ Permanent Meta Token ] ──────► [ Meta Graph API Client ] ──► [ Instagram Live Feed ]
                                          │
                                          ├── 1. Uploads to CDN
                                          ├── 2. Publishes to @bankauctions_deals
                                          ├── 3. Retrieves Live Permalink
                                          ├── 4. Records in InstagramPost DB Table
                                          └── 5. Auto-Deletes Local Temp Files (0 MB Disk Usage)
```

### 1. Architectural Building Photo Prioritization
- **Facade Elevation First**: Ranks and selects properties with `VERIFIED_SCHEME_PHOTO` (authentic multi-story residential towers and commercial business park elevations from Magicbricks, 99acres, and developer filings).
- **Intelligent Photo Filtering**: Scans photo metadata to reject surveyor door locks, electricity meters, legal notices, or street clutter.
- **Strict Visual Deduplication**: Hashes every image fingerprint so no two posts in a batch share the same building image.

### 2. Luxury 4:5 Poster Design Standard (`creative_generator.py`)
- **Top Navy Ribbon & Option 1 Branding**: Corporate bank branding (SBI/Baroda vermillion), official gavel icon, and the **KP Logo** housed in an ivory capsule with a 2px metallic gold border.
- **Two-Tone Luxury Serif Title**: First words in dark navy and accent words in warm gold (`Playfair Display` / `Georgia Bold`).
- **Dynamic Text Fitting & Zero Truncation**: Automatic font auto-scaling guarantees full city names (`Ahmedabad`, `Gandhinagar`) and building titles are never clipped, overflowed, or truncated mid-word (no `"Ahm"` cutoffs).
- **Hero Photo in Gold Border**: Real site photo framed in a 3.5px gold border with native badges (`📷 ACTUAL SITE INSPECTION PHOTO` and `✅ VERIFIED PHYSICAL POSSESSION`).
- **Dual Price Cards**: Dark navy reserve price card contrasted against an ivory market value card with an instant upside badge (`📈 Instant Upside: + ₹ X.XX Lakhs (Save XX%)`).
- **3-Column Specs Row**: Clean floating specs card for `Auction Date`, `Possession Type` (in green), and `Property Type`.
- **Wave Clearance & 3D Gold CTA**: Bottom wave dips downward in the center (`y=1315`), guaranteeing a 21px buffer for Possession Type, above a 3D gold button: `COMMENT "DEAL" OR DM / FOR FULL TENDER NOTICE PDF`.

### 3. Automated 16-Point Verifier Gate (`verify_auction_poster.py`)
Every creative must pass an automated inspection suite before reaching the API:
- **Geometry & Contrast**: Validates exact `1080x1350` canvas, navy header luminance, Option 1 KP Logo capsule presence, price card contrast, and 21px wave buffer clearance.
- **Photo Integrity**: Evaluates pixel standard deviation (`std > 10`) to catch blank, solid-color, or corrupted images.
- **Text Anomaly Hunter**: Scans rendered text for partial words, dangling commas, unclosed parentheses, or trailing prepositions.
- **Financial Logic**: Asserts `Reserve Price > 0`, `Market Value >= Reserve Price`, and valid discount percentage math.
- **Diagnostic Output**: Generates `[image]_audit.png` outlining verified zones in green and defect highlights in red.

### 4. Never-Expiring Meta Token & API Client (`generate_forever_token.py`)
- Automatically exchanges 1-hour Graph API Explorer tokens into **Never-Expiring Page Access Tokens (`expires_at: 0`)** via Meta's `oauth/access_token` and `me/accounts` endpoints.
- Stored permanently in Windows Registry (`BANK_AUCTION_AUTO_META_TOKEN`).
- Respects Meta's rolling 24-hour publishing quotas (100 posts/day) with built-in 15-second safety delays between consecutive posts.

### 5. CLI Automation Commands

```powershell
# 1. Publish batch of verified building deals (e.g. 10 or 25)
python backend/publish_batch_10.py 10

# 2. Publish a specific property by ID
python backend/publish_deal_to_instagram.py eauc_1833285

# 3. Run the automated 16-point verifier on any image
python backend/verify_auction_poster.py <path_to_image.png>

# 4. Exchange/Refresh Permanent Never-Expiring Meta Token
python backend/generate_forever_token.py

# 5. Django Management Command
python backend/manage.py post_daily_instagram --limit 10
```

---

## 🧪 Testing & Quality Assurance

The codebase enforces strict test coverage across authentication, cryptographic security, API schemas, scrapers, and data normalization:

```powershell
# Execute the full Django test suite
cd backend
python manage.py test auctions
```

**Results**:
```
Ran 261 tests in 37.145s
OK (skipped=10)
```
- **Security Tests**: Validate HMAC signature verification, timestamp expiration, replay rejection, and AES-GCM payload encryption.
- **SEO & Routing Tests**: Ensure `/sitemap.xml`, `/robots.txt`, `/llms.txt`, and programmatic landing pages return `200 OK` with valid content types.
- **Due Diligence Tests**: Confirm SARFAESI calculations, EMD percentages, possession flags, and CERSAI ID formatting.

---

## 🚀 Local Development Setup

### Prerequisites
- Python 3.11+
- Git

### Installation Steps

1. **Clone the Repository**:
   ```powershell
   git clone https://github.com/nirmalpopatpre-coder/KP-Auction-Realty.git
   cd KP-Auction-Realty
   ```

2. **Set Up Python Virtual Environment**:
   ```powershell
   cd backend
   python -m venv venv
   .\venv\Scripts\activate       # On Linux/macOS: source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Run Database Migrations**:
   ```powershell
   python manage.py migrate
   ```

4. **Launch Local Server**:
   ```powershell
   python manage.py runserver 127.0.0.1:8000
   ```
   - Web Platform: `http://127.0.0.1:8000/`
   - API Health Check: `http://127.0.0.1:8000/api/v1/health`
   - Machine-Readable Index: `http://127.0.0.1:8000/llms.txt`

---

## 📄 License & Legal Notice

This software is developed for institutional distressed asset intelligence. Real estate e-auctions are governed by the **SARFAESI Act, 2002**, the **Security Interest (Enforcement) Rules, 2002**, and the **Recovery of Debts and Bankruptcy Act, 1993 (DRT)**.

*Disclaimer: KP Auction Realty is an independent institutional analytics and due diligence platform. All EMD remittances and auction bids must be conducted directly with the respective lending institution as stipulated in the official statutory auction proclamation.*

## 👥 User Modes

The platform offers three distinct user experience modes that control the level of property detail and features displayed. Access to certain modes is gated behind authentication.

### Basic Mode (default)

- **Target audience:** Public investors and casual browsers.
- **Features:** Shows essential property details—price, location, basic images.
- **UI:** Toolbar button `Basic` (highlighted in dark theme). 
- **Access:** Available to anyone without login.

### Advance Mode

- **Target audience:** Verified bidders and institutional users.
- **Features:** Full SARFAESI dossier, Jantri tax, legal documents, 360° street‑view, and full photo gallery.
- **UI:** Toolbar button `Advance`. When clicked by an unauthenticated user the **Login/Benefits modal** appears, prompting sign‑in.
- **Access control:** Gated – the UI disables the button for unauthenticated users and redirects to the login‑benefits popup.

### KP Recommended (Hot Deals)

- **Target audience:** Logged‑in users looking for curated, high‑value deals.
- **Features:** Curated “KP Recommended” filter that surfaces vetted hot deals.
- **UI:** Filter button toggles `KP Recommended`. If the user is not logged in the same **Login/Benefits modal** is shown.
- **Access control:** Only visible after authentication; the button is disabled otherwise.

> **Note:** All mode switches persist in `localStorage` (`bankauction_mode` / `bankauction_mode_v2`) and are restored on page load.

These sections mirror the style of the existing **Login / Sign‑Up** documentation and explain the gating behavior implemented in `frontend/public/index.html`.
