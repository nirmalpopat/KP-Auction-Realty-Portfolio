# 🏦 BankAuction.AI — Django REST Framework Backend

An enterprise-grade, scalable Django REST Framework (DRF) backend engineered specifically for institutional SARFAESI & DRT property intelligence.

---

## 🌟 Highlights & Architecture

1. **Django ORM & Relational Schema (`auctions/models.py`)**:
   - `Property` model indexing auction IDs, reserve prices, EMD amounts, legal possession status (`Physical Possession` vs `Symbolic Possession`), and SARFAESI AI due diligence.
   - Built-in SQLite database (`db.sqlite3`), seamlessly swappable with **PostgreSQL + PostGIS** for production GIS queries.

2. **100% Contract-Compatible REST API v1 (`auctions/views.py`)**:
   - Matches the existing Node.js API responses byte-for-byte, ensuring immediate compatibility with Web, Android, and iOS clients.
   - Endpoints:
     - `GET /api/v1/health`: Cluster health & property metrics.
     - `GET /api/v1/meta`: Real-time aggregations (banks, micro-market localities, categories, physical vs symbolic possession counts).
     - `GET /api/v1/properties`: Full-text search (`q`), multi-facet filtering (`category`, `possession`, `bank`, `locality`, `minPrice`, `maxPrice`), and sorting (`price_asc`, `price_desc`, `score_desc`).
     - `GET /api/v1/properties/<id>/`: Single asset lookup by auction ID or internal ID.
     - `POST /api/v1/chat`: NLP Due Diligence & legal reasoning engine with Chain-of-Thought (CoT) and budget parsing.

3. **Enterprise Django Admin (`/admin/`)**:
   - Instant graphical curation suite to moderate, verify, and correct scraped bank auction notices and reserve prices.
   - Search by borrower, bank, branch, auction ID, or description.
   - Filter by asset category, bank, possession type, or city.
   - Pre-configured superuser:
     - **Username:** `admin`
     - **Password:** `admin`

4. **Multi-Origin CORS Enabled**:
   - Pre-configured with `django-cors-headers` to support web clients (`http://localhost:8001`, `http://localhost:3000`), mobile apps (Capacitor/React Native), and Android emulators (`10.0.2.2`).

---

## 🚀 Quick Start

### 1. Run Server
From the root repository:
```cmd
start_django.bat
```
Or directly:
```powershell
cd backend_django
python manage.py runserver 0.0.0.0:8000
```

### 2. Available URLs:
- **API Health:** `http://localhost:8000/api/v1/health`
- **Properties List:** `http://localhost:8000/api/v1/properties`
- **Metadata Aggregations:** `http://localhost:8000/api/v1/meta`
- **Django Admin Panel:** `http://localhost:8000/admin/` (Login: `admin` / `admin`)

---

## 🛠️ Management Commands

- **Reload Data:**
  ```powershell
  python manage.py load_properties
  ```
- **Create Admin Superuser:**
  ```powershell
  python manage.py create_admin
  ```
- **Backfill bank officer contacts** (new saves are captured automatically; contacts are never deleted):
  ```powershell
  python manage.py sync_bank_contacts
  ```
- **Autonomous Instagram Daily Publishing**:
  ```powershell
  python manage.py post_daily_instagram --limit 10
  ```
- **Batch Publisher with Architectural Building Photo Prioritization**:
  ```powershell
  python publish_batch_10.py 10
  ```
- **Automated 16-Point Quality Verifier**:
  ```powershell
  python verify_auction_poster.py <path_to_image.png>
  ```
- **Never-Expiring Meta Token Generator**:
  ```powershell
  python generate_forever_token.py
  ```

---

## 📸 Instagram Publishing Engine (`auctions/instagram/`)

- **Option 1 KP Branding**: Top-right ivory capsule with 2px gold border housing `kp_logo.png`.
- **Architectural Elevation Engine**: Prioritizes `VERIFIED_SCHEME_PHOTO` (towers, business hubs) and rejects surveyor door locks, electricity meters, and entrance gates.
- **Visual Deduplication**: Enforces strict unique scheme hashing per batch.
- **Dynamic Text Fitting**: Zero mid-word truncation; full city and property names guaranteed.
- **Audit Table (`InstagramPost`)**: Tracks live permalinks, Meta media IDs, and publication timestamps directly in the database.
- **On-the-fly Disk Cleanup**: Automatically unlinks all temporary downloaded images and generated posters after upload to maintain 0 MB local storage.

---

## 🧪 Tests

```powershell
python manage.py test auctions                              # full suite
python manage.py test auctions.tests.scenarios              # feature, API, negative & security scenarios
python manage.py test auctions.tests.user_journeys          # end-to-end journeys J-01 .. J-04
python manage.py test auctions.tests.scenarios.test_admin   # a single feature area
python manage.py test auctions.tests.daily_scraper          # daily scraper, all six sources (offline fixtures)

# Live: scrape ONE real property from every portal into the test DB and verify it end to end
$env:LIVE_SCRAPER_TESTS = "1"; python manage.py test auctions.tests.daily_scraper.test_live_one_property_per_source -v 2
```

```text
auctions/tests/
├── helpers.py                      # ApiTestCase base, fixtures (load_catalog, make_properties), rupees(), bearer()
├── scraper_fixtures.py             # offline stand-ins for the six auction portals (FakePortals)
├── test_ai_advisor.py              # AI advisor NLU edge cases
├── test_photo_accuracy_gis.py      # photo provenance & GIS regression
├── scenarios/                      # one module per feature area
│   ├── test_catalog_search_and_filters.py
│   ├── test_property_detail_and_tender_kit.py
│   ├── test_ai_chat_api.py
│   ├── test_authentication.py
│   ├── test_my_properties.py
│   ├── test_activity_tracking.py
│   ├── test_admin.py
│   ├── test_admin_automation.py    # admin "Automation Results" page API
│   ├── test_admin_bank_coverage.py # admin "Bank Coverage" tab API + bank-name normalisation
│   ├── test_bank_contacts.py       # permanent authorised-officer contact directory
│   └── test_security.py
├── daily_scraper/                  # daily job + data sources (docs/testing/scenarios/DAILY_SCRAPER_AND_SOURCES.md)
│   ├── test_sources_offline.py             # one property per portal through the real parsers
│   ├── test_job_orchestration.py           # dry run, cache, expiry, --limit, failures, audit, CLI, backoff
│   └── test_live_one_property_per_source.py  # opt-in live check (LIVE_SCRAPER_TESTS=1)
└── user_journeys/                  # one module per journey
    ├── test_j01_guest_discovery.py
    ├── test_j02_investor_shortlist_to_bid.py
    ├── test_j03_ai_research_and_comparison.py
    └── test_j04_admin_management.py
```

Test names carry the IDs (`TC-*`, `API-*`, `J-*`, `SEC-*`, ...) from the manual test plan in [`docs/testing/`](../docs/testing/README.md), which mirrors the same split into `scenarios/` and `user-journeys/`. UI-only cases (layout, lightbox, responsive) remain manual.
