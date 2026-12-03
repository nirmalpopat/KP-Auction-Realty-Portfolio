# Feature Scenario Test Cases

Part of the [test plan](../README.md); environment, test data and roles are defined there.
Automated in `backend/auctions/tests/scenarios/` (one module per feature area) and `backend/auctions/tests/test_ai_advisor.py`.

- [6. Detailed Feature Test Cases](#6-detailed-feature-test-cases)
- [8. Detailed API Test Cases](#8-detailed-api-test-cases)
- [9. Detailed AI Chat Advisor Test Matrix](#9-detailed-ai-chat-advisor-test-matrix)
- [10. UI/UX Detailed Validation](#10-uiux-detailed-validation)
- [11. Negative, Boundary & Security Testing](#11-negative-boundary--security-testing)

---

## 6. Detailed Feature Test Cases

### 6.1 Homepage & Catalog Display

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-HOME-001 | Verify homepage loads successfully | Server running | 1. Navigate to `http://localhost:8001/` 2. Wait for page load | Page loads with header, hero banner, filters, property cards. No console errors. | P0 | Smoke |
| TC-HOME-002 | Verify hero banner content | Homepage loaded | 1. Check banner text, live badge, stats cards | Shows "KP Auction Realty - Verified Bank Auction Assets", live badge, 4 KPI cards (Active Catalog, Possession Ready, Reserve Entry, Statutory Audit) with values | P0 | UI |
| TC-HOME-003 | Verify property count display | Properties loaded | 1. Check count pill in hero and filter bar | Shows correct count (e.g., "52 Properties Found") matching API response | P0 | Data |
| TC-HOME-004 | Verify property cards structure | Cards visible | 1. Inspect a property card | Card shows image, auction ID, price, location, bank, possession type, auction date, bookmark icon, view details button | P0 | UI |
| TC-HOME-005 | Verify default sorting | Initial load | 1. Check property order | Sorted by highest image accuracy score, then investment score desc by default | P1 | Logic |
| TC-HOME-006 | Verify pagination | >12 properties exist | 1. Scroll to bottom 2. Check pagination controls | Shows page numbers, next/prev buttons. 12 items per page displayed | P0 | Functional |
| TC-HOME-007 | Navigate to page 2 | On page 1 | 1. Click page 2 or next | Different properties load, URL/state updates, scroll to top | P0 | Functional |

### 6.2 Search Functionality

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-SEARCH-001 | Search by auction ID | Homepage loaded | 1. Enter `#891198` in search bar 2. Type and observe | Property with auction ID 891198 displayed immediately (debounced) | P0 | Functional |
| TC-SEARCH-002 | Search by locality name | Homepage loaded | 1. Enter `Paldi` in search | All properties in Paldi locality shown | P0 | Functional |
| TC-SEARCH-003 | Search by bank name | Homepage loaded | 1. Enter `Bank of Baroda` | Properties from Bank of Baroda displayed | P0 | Functional |
| TC-SEARCH-004 | Search by borrower name (partial) | Homepage loaded | 1. Enter partial borrower name | Matching properties returned | P1 | Functional |
| TC-SEARCH-005 | Search with multiple terms | Homepage loaded | 1. Enter `Paldi flat` | Properties matching both terms shown | P1 | Functional |
| TC-SEARCH-006 | Clear search | Results filtered | 1. Clear search input (X button or backspace) | All properties restored, filters remain as-is | P0 | Functional |
| TC-SEARCH-007 | Mobile search bar works | Mobile view | 1. Use mobile search input | Same functionality as desktop search | P1 | Responsive |

### 6.3 Advanced Filtering

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-FILT-001 | Open unified filter modal | Homepage loaded | 1. Click "All Filters" button | Modal opens with all 7 categories visible, category quick-jump bar shown | P0 | UI |
| TC-FILT-002 | Filter by corridor - West Prime | Modal open | 1. Click "West Prime (Paldi · Navrangpura)" 2. Apply/close modal | Only properties in West Prime corridor shown, badge updated | P0 | Functional |
| TC-FILT-003 | Filter by city/locality dropdown | Modal open | 1. Select `Paldi` from city dropdown | Properties filtered to Paldi | P0 | Functional |
| TC-FILT-004 | Filter by property category - Residential | Modal open | 1. Select Residential checkbox/button | Only residential properties shown | P0 | Functional |
| TC-FILT-005 | Filter by possession - Physical | Modal open | 1. Select Physical Possession | Only physical possession properties shown | P0 | Functional |
| TC-FILT-006 | Filter by price range | Modal open | 1. Set min 2000000, max 5000000 2. Apply | Properties between 20L-50L displayed | P0 | Functional |
| TC-FILT-007 | Filter by bank - multi select | Modal open | 1. Select Bank of Baroda and PNB | Properties from either bank shown | P0 | Functional |
| TC-FILT-008 | Filter by auction timeline - Next 2 days | Modal open | 1. Select "Next 2 Days" | Properties auctioning within 2 days shown with urgency badges | P0 | Functional |
| TC-FILT-009 | Filter by re-auction | Modal open | 1. Check "Re-Auction Properties" | Only properties with re_auction_count > 1 shown | P1 | Functional |
| TC-FILT-010 | Filter by bank loan available | Modal open | 1. Check "Bank Loan Available" | Properties with is_loan_available=True shown | P1 | Functional |
| TC-FILT-011 | Filter by discount >= 20% | Modal open | 1. Check "High Discount (>=20%)" | Properties with discount >= 20% shown | P1 | Functional |
| TC-FILT-012 | Apply multiple filters together | Modal open | 1. Apply corridor + category + possession + price range | Results match ALL applied filters (AND logic) | P0 | Logic |
| TC-FILT-013 | Active filter pills display | Filters applied | 1. Check filter bar | Pills show each active filter with remove (X) button | P0 | UI |
| TC-FILT-014 | Remove individual filter via pill | Filters applied | 1. Click X on a filter pill | That filter removed, results update, pill disappears | P0 | Functional |
| TC-FILT-015 | Reset all filters | Multiple filters applied | 1. Click "Reset Filters" button | All filters cleared, all properties shown, pills hidden | P0 | Functional |
| TC-FILT-016 | KP Recommended preset | Homepage loaded | 1. Click "KP Recommended" button | Applies preset filters (1-6 days, 10L-50L, physical, prime belts), results update, preset active | P1 | Functional |

### 6.4 Property Detail View

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-PDP-001 | Open property detail | Catalog loaded | 1. Click any property card | Detail view opens, URL/state changes, catalog hidden | P0 | Navigation |
| TC-PDP-002 | Verify header section | Detail view open | 1. Check header | Shows auction ID, title/project name, location, bank, possession badge, urgency badge, price | P0 | UI |
| TC-PDP-003 | Image gallery display | Detail view open | 1. Check main image and thumbnails | Main image displayed, thumbnails scrollable, verified photos shown (not notices/blueprints) | P0 | UI |
| TC-PDP-004 | Image lightbox | Gallery visible | 1. Click main image 2. Navigate with arrows/keyboard (←/→/Esc) | Lightbox opens, images navigable, closes on Esc/click outside | P0 | Functional |
| TC-PDP-005 | Auction details card | Detail view open | 1. Check "Auction Details" section | Shows Reserve Price, EMD, Auction Date/Time, EMD Deadline, Auction Type, Service Provider | P0 | Data |
| TC-PDP-006 | Property details card | Detail view open | 1. Check "Property Details" | Shows Asset Category, Property Type, Possession Type, Area, Address, City, Pincode | P0 | Data |
| TC-PDP-007 | Bank details card | Detail view open | 1. Check bank section | Shows Bank name, Branch, Authorized Officer (if available), Contact details | P0 | Data |
| TC-PDP-008 | GIS Map display | Detail view open | 1. Scroll to map section | Leaflet map loads with property pin, can zoom/pan, popup shows property info | P0 | Functional |
| TC-PDP-009 | AI Due Diligence section | Detail view open | 1. Check AI Due Diligence | Shows Investment Score, Verdict, Advantages (2-4), Disadvantages/Risks (2-4) | P0 | Data |
| TC-PDP-010 | Legal & financial info | Detail view open | 1. Check relevant sections | Jantri analysis, capital flow, possession timeline visible if available | P1 | Data |
| TC-PDP-011 | Documents section | Detail view open | 1. Check documents | Lists auction documents/PDFs, "View Notice PDF" links work | P0 | Functional |
| TC-PDP-012 | 360° Virtual Tour | Property has tour | 1. Scroll to 360° section | Pannellum loads, scenes navigable, WebGL textures load via proxy | P1 | Functional |
| TC-PDP-013 | Street View integration | Property has coords | 1. Check Street View section | Google Street View embed loads with correct location | P1 | Functional |
| TC-PDP-014 | Tender Kit download | Detail view open | 1. Click "Download Tender Kit" button 2. Check download | PDF downloads with filename `SARFAESI_Tender_Kit_<auction_id>.pdf`, contains property details | P0 | Functional |
| TC-PDP-015 | Shortlist from detail view | Detail view open (logged in) | 1. Click bookmark/save button | Button state changes, added to shortlist, count updates in navbar | P0 | Functional |
| TC-PDP-016 | Share/contact options | Detail view open | 1. Check contact buttons | Call and WhatsApp buttons present with correct numbers/links | P1 | UI |
| TC-PDP-017 | Navigation back to catalog | Detail view open | 1. Click back button or header logo | Returns to catalog, previous filters/search state preserved | P0 | Navigation |
| TC-PDP-018 | Advance vs Basic view mode | Toggle in navbar/toolbar | 1. Switch between Basic and Advance | Basic shows essential info, Advance shows full dossier (more sections) | P1 | Functional |

### 6.5 Authentication & User Management

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-AUTH-001 | Open auth modal | Guest user | 1. Click "Login / Sign Up" in navbar | Auth modal opens with Login and Sign Up tabs | P0 | UI |
| TC-AUTH-002 | Sign up new user | Auth modal open | 1. Go to Sign Up tab 2. Enter mobile (10 digits), first name, last name, email, DOB 3. Click Sign Up | Success message, modal closes, user chip appears in navbar with initials/name | P0 | Functional |
| TC-AUTH-003 | Login existing user | Auth modal open | 1. Go to Login tab 2. Enter registered mobile 3. Click Login | Success message, logged in, user chip shown | P0 | Functional |
| TC-AUTH-004 | Login unregistered mobile | Auth modal open | 1. Enter unregistered mobile 2. Click Login | Error "Mobile number not registered yet. Please complete Sign Up" with option to sign up | P0 | Negative |
| TC-AUTH-005 | Invalid mobile validation | Auth modal open | 1. Enter 9 digits or letters 2. Try to submit | Validation error shown, cannot submit | P0 | Validation |
| TC-AUTH-006 | Admin login | Auth modal open | 1. Go to Login tab 2. Enter `9999999999` 3. Click Login | Admin logged in, "Admin Screen" button appears in navbar | P0 | Functional |
| TC-AUTH-007 | Non-admin admin login attempt | Auth modal open (regular user mobile) | 1. Try to login with non-admin mobile via admin context | Error "This mobile number is not authorized for Admin access" | P0 | Security |
| TC-AUTH-008 | Open user profile | Logged in user | 1. Click user chip in navbar | User profile modal opens showing personal info and properties | P0 | UI |
| TC-AUTH-009 | Update profile | Profile modal open | 1. Edit first name/email/DOB 2. Save | Profile updated, changes reflected | P1 | Functional |
| TC-AUTH-010 | View my properties in profile | Logged in user with shortlisted properties | 1. Open profile modal | "My Properties" section shows shortlisted properties with details | P0 | Functional |
| TC-AUTH-011 | View activity history | Logged in user | 1. Open profile modal | Shows search history, viewed properties with time spent, recent activities | P2 | Functional |
| TC-AUTH-012 | Session persistence | Logged in | 1. Refresh page | User still logged in (token from localStorage) | P1 | Functional |
| TC-AUTH-013 | Logout | Logged in | 1. Click logout (if available) or clear session | User logged out, auth buttons return | P1 | Functional |

### 6.6 My Properties/Shortlist

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-MYP-001 | Shortlist property from card (logged in) | Logged in user, catalog view | 1. Click bookmark icon on property card | Icon changes state, property added to shortlist, navbar count increases | P0 | Functional |
| TC-MYP-002 | Shortlist property from detail view | Logged in user, detail view | 1. Click bookmark button in detail view | Property shortlisted, button state updates | P0 | Functional |
| TC-MYP-003 | Cannot shortlist as guest | Guest user | 1. Click bookmark icon | Prompts login or redirects to auth modal | P0 | Security |
| TC-MYP-004 | View My Properties | Logged in with shortlisted items | 1. Click "My Properties" in navbar 2. Or filter by saved | Catalog shows only shortlisted properties, count correct | P0 | Functional |
| TC-MYP-005 | Remove from shortlist | My Properties view | 1. Click bookmark/remove on property | Property removed, count decreases, disappears from view | P0 | Functional |
| TC-MYP-006 | Shortlist count accuracy | Multiple actions | 1. Add/remove several properties | Navbar count always matches actual shortlisted count | P0 | Data |
| TC-MYP-007 | Shortlist persists after refresh | Properties shortlisted | 1. Refresh page | Shortlisted properties still marked as saved | P1 | Persistence |

### 6.7 Admin Panel

| TC ID | Test Case Title | Pre-conditions | Test Steps | Expected Result | Priority | Type |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| TC-ADM-001 | Access admin screen | Admin logged in | 1. Click "Admin Screen" button in navbar | Admin screen opens (full page/modal), admin dashboard visible | P0 | Functional |
| TC-ADM-002 | View users list | Admin screen open | 1. Navigate to Users tab/section | All registered users listed with mobile, name, role, created date | P0 | Functional |
| TC-ADM-003 | View user details | Users list visible | 1. Click on a user | User detail view shows profile info, assigned properties, activity logs | P0 | Functional |
| TC-ADM-004 | Assign property to user | User detail open | 1. Select property from dropdown/list 2. Click Assign | Property assigned successfully, appears in user's properties | P0 | Functional |
| TC-ADM-005 | View activity logs for user | User detail open | 1. Check activity section | Search history, viewed properties, actions, timestamps displayed | P1 | Functional |
| TC-ADM-006 | Access scraper console | Admin logged in | 1. Click "Scraper" button (desktop or mobile quick bar) | Scraper console drawer opens at bottom | P1 | Functional |
| TC-ADM-007 | Run delta crawl | Scraper console open | 1. Click "Run Delta Crawl" | Console shows streaming logs, steps execute, completion message shown | P1 | Functional |
| TC-ADM-008 | Non-admin cannot access admin | Regular user logged in | 1. Try to access admin screen | Button not visible or access denied | P0 | Security |
| TC-ADM-009 | Admin screen responsive | Admin screen open, resize | 1. Test on mobile/tablet | Layout adapts, all functions accessible | P2 | Responsive |
| TC-ADM-010 | Automation Results is admin-only | Guest / regular user | 1. Call `GET /api/v1/admin/automation` | 403 for guest and investor | P0 | Security |
| TC-ADM-011 | Per-portal catalog counts | Admin, properties from several portals | 1. Open "6. Automation Results" tab | One card per automated portal (7, incl. Hecta) with In catalog / Live on site / Added 7d; legacy source labels counted under their portal; non-automated sources listed separately | P0 | Data |
| TC-ADM-012 | Portal health badges | Runs recorded | 1. Check each portal card | Healthy (listings scanned), 0 listings returned, Failed (with error text), Not tracked per portal yet, Never run - based on that portal's latest run | P0 | Functional |
| TC-ADM-013 | 7-day totals exclude dry / old runs | Live, dry-run and 10-day-old runs | 1. Check summary cards and card footers | Only live runs from the last 7 days counted | P1 | Logic |
| TC-ADM-015 | Properties without a photo | Properties with unit photo, building-only photo and no photo | 1. Check "Without photo" card, portal cards and the "Properties Without a Photo" list | Counts split into Unit / Building only / No photo per portal; every no-photo property listed with portal, bank, auction date, "Open on site" and source-portal links | P0 | Data |
| TC-ADM-016 | Bank Coverage is admin-only | Guest / regular user | 1. Call `GET /api/v1/admin/bank-coverage` | 403 for guest and investor | P0 | Security |
| TC-ADM-017 | Institutions covered | Properties from banks, HFCs, NBFCs, ARCs, DRT and unnamed sellers | 1. Open "7. Bank Coverage" tab | Institutions covered (excl. tribunals/unnamed), banks covered (public / private / other), properties with no bank name, name variants merged | P0 | Data |
| TC-ADM-018 | Properties under each bank | Same | 1. Check the table, type filters and search | One row per institution, sorted by property count; live / upcoming / physical / no-photo counts, reserve range, source portals and merged name variants | P0 | Data |
| TC-ADM-019 | Officer contacts are permanent | A property with an authorised-officer name and mobile | 1. Save the property 2. Delete it / let the auction expire | Contact stays in the directory; later listings with the same number add names, portals and auction IDs instead of duplicating | P0 | Data |
| TC-ADM-020 | Contacts per bank with Call / WhatsApp | Contacts for several banks | 1. Open "7. Bank Coverage" 2. Click "📞 N contacts" on a bank | Every unique mobile for that bank with officer name (or "Name not published"), designation, auctions, portals; Call opens `tel:+91…`, WhatsApp opens `wa.me/91…` with a prefilled message; numbers shared with another bank are flagged | P0 | Functional |
| TC-ADM-021 | Helpline numbers excluded | One number listed under 5+ banks; a bank whose properties all expired | 1. Check the contacts and summary | Portal / helpline numbers are not shown as officers; the expired bank still appears with its contacts | P1 | Data |
| TC-ADM-014 | Run history table | Several runs | 1. Scroll to Run History | Newest first; mode (Live / Dry run / limit), status, scanned/new/enriched/merged, duration, per-portal breakdown and errors | P1 | Functional |

---

## 8. Detailed API Test Cases

### 8.1 Health & Meta

| TC ID | Endpoint | Method | Headers | Body | Expected Status | Expected Response Fields | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-01-001 | `/api/v1/health` | GET | - | - | 200 | `status`, `version`, `totalProperties`, `imageReadiness` | P0 |
| API-01-002 | `/api/v1/meta` | GET | - | - | 200 | `success`, `totalCount`, `banks`, `localities`, `categories`, `possessionCounts`, `auctionTimelineCounts` | P0 |

### 8.2 Properties

| TC ID | Endpoint | Method | Headers | Body/Params | Expected Status | Expected Response Fields | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-02-001 | `/api/v1/properties` | GET | - | - | 200 | `success`, `page`, `limit`, `total`, `totalPages`, `data[]` | P0 |
| API-02-002 | `/api/v1/properties?q=Paldi` | GET | - | q=Paldi | 200 | Filtered results containing Paldi properties | P0 |
| API-02-003 | `/api/v1/properties?category=residential` | GET | - | category=residential | 200 | Only residential properties | P0 |
| API-02-004 | `/api/v1/properties?possession=physical` | GET | - | possession=physical | 200 | Only physical possession | P0 |
| API-02-005 | `/api/v1/properties?minPrice=2000000&maxPrice=5000000` | GET | - | price range | 200 | Properties in range | P0 |
| API-02-006 | `/api/v1/properties?auction_days=2` | GET | - | auction_days=2 | 200 | Properties with daysUntilAuction <= 2 | P0 |
| API-02-007 | `/api/v1/properties?bank=Bank%20of%20Baroda` | GET | - | bank filter | 200 | Bank of Baroda properties | P0 |
| API-02-008 | `/api/v1/properties/891198` | GET | - | pk=891198 | 200 | Full property object with all fields | P0 |
| API-02-009 | `/api/v1/properties/INVALID` | GET | - | invalid pk | 404 | `success: false`, `error` message | P0 |
| API-02-010 | `/api/v1/properties/891198/tender-kit` | GET | - | pk=891198 | 200 | Content-Type: application/pdf, attachment | P0 |
| API-02-011 | `/api/properties` (legacy) | GET | - | - | 200 | Backward compatible format | P1 |

### 8.3 Authentication

| TC ID | Endpoint | Method | Headers | Body | Expected Status | Expected Response Fields | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-03-001 | `/api/v1/auth/signup` | POST | Content-Type: application/json | `{"mobile":"9876543210","firstName":"Test","lastName":"User","email":"test@test.com","dob":"1990-01-01"}` | 200 | `success`, `token`, `user{...}`, `isNewUser` | P0 |
| API-03-002 | `/api/v1/auth/login` | POST | Content-Type: application/json | `{"mobile":"9876543210"}` | 200 | `success`, `token`, `user{...}` | P0 |
| API-03-003 | `/api/v1/auth/login` | POST | Content-Type: application/json | `{"mobile":"1111111111"}` | 404 | `success: false`, `requiresSignup: true` | P0 |
| API-03-004 | `/api/v1/auth/admin-login` | POST | Content-Type: application/json | `{"mobile":"9999999999"}` | 200 | `success`, `token`, `user{role:'ADMIN'}` | P0 |
| API-03-005 | `/api/v1/auth/admin-login` | POST | Content-Type: application/json | `{"mobile":"9876543210"}` | 403 | `success: false`, `error` about not authorized | P0 |
| API-03-006 | `/api/v1/auth/me` | GET | Authorization: Bearer {token} | - | 200 | `success`, `user{...with properties}` | P0 |
| API-03-007 | `/api/v1/auth/me` | GET | - | - | 401 | `success: false`, `error` | P0 |
| API-03-008 | `/api/v1/auth/me` | PUT | Authorization: Bearer {token} | `{"firstName":"Updated"}` | 200 | `success`, updated user | P1 |

### 8.4 User Properties & Activity

| TC ID | Endpoint | Method | Headers | Body | Expected Status | Expected Response Fields | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-04-001 | `/api/v1/user/properties` | GET | Authorization: Bearer {token} | - | 200 | User's properties list | P0 |
| API-04-002 | `/api/v1/user/properties/toggle` | POST | Authorization: Bearer {token} | `{"propertyId":"eauc_891198"}` or `{"auctionId":"891198"}` | 200 | Toggle result, property added/removed | P0 |
| API-04-003 | `/api/v1/user/activity` | POST | Authorization: Bearer {token} | Activity data | 200 | Activity logged | P2 |

### 8.5 Chat

| TC ID | Endpoint | Method | Headers | Body | Expected Status | Expected Response Fields | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-05-001 | `/api/v1/chat` | POST | Content-Type: application/json | `{"message":"Show me physical properties under 40 lakhs"}` | 200 | `success`, `reply`, `matchedProperties[]`, `matchedCount` | P0 |
| API-05-002 | `/api/v1/chat` | POST | Content-Type: application/json | `{"query":"Compare #891198 and #903008"}` | 200 | Comparison result | P0 |
| API-05-003 | `/api/chat` (legacy) | POST | Content-Type: application/json | `{"message":"BoB properties"}` | 200 | Backward compatible response | P1 |

### 8.6 Image Proxy

| TC ID | Endpoint | Method | Headers | Body/Params | Expected Status | Expected Response | Priority |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| API-06-001 | `/api/v1/proxy-image?url=https://cdn.baanknet.com/...` | GET | - | Whitelisted CDN | 200 | Image content, CORS headers, Cache-Control | P0 |
| API-06-002 | `/api/v1/proxy-image?url=https://evil.com/image.jpg` | GET | - | Non-whitelisted | 400 | Error message | P0 |

---

## 9. Detailed AI Chat Advisor Test Matrix

Based on the comprehensive tests in `backend/auctions/tests/test_ai_advisor.py`, these are critical scenarios to validate.

### 9.1 Possession Type Detection (Typo Tolerant)

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-DET-001 | "symbolc property" | Only Symbolic properties | No physical properties in results, "Symbolic Only" in activeFilters |
| AIC-DET-002 | "physicl property" | Only Physical properties | All results have physical possession |
| AIC-DET-003 | "phisical possession" | Only Physical properties | Correctly filtered |
| AIC-DET-004 | "not symbolic property" | Physical Only (inverted) | Negative filter works, physical only |
| AIC-DET-005 | "without litigation" | Physical Only | Negative context handled |
| AIC-DET-006 | "do not give any symbolic possession" | Physical Only (Hinglish/English) | Works |

### 9.2 Bank Detection & Multi-Bank Queries

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-BANK-001 | "BoB properties" | Bank of Baroda properties | All results from BoB |
| AIC-BANK-002 | "PNB auctions in Ahmedabad" | PNB properties | Correct bank match |
| AIC-BANK-003 | "UBOI properties" | Union Bank properties | Abbreviation mapped |
| AIC-BANK-004 | "BoB or PNB or Union Bank properties" | Properties from any of these banks | OR logic works, multiple banks returned |
| AIC-BANK-005 | "Show me SBI properties" | SBI properties (if exist) or handled | Correct mapping |

### 9.3 Location & Multi-Locality

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-LOC-001 | "properties in Paldi, Vatva or Nikol" | Properties from any of these localities | OR logic across localities |
| AIC-LOC-002 | "flat inPaldi" (concatenated) | Paldi properties | Concatenation handled |
| AIC-LOC-003 | "flats in navrngpura" (typo) | Navrangpura properties | Fuzzy matching works |
| AIC-LOC-004 | "property near airport" | Properties near airport mapped to localities | Landmark mapping works |
| AIC-LOC-005 | "flat near sg highway" | SG Highway corridor properties | Landmark mapping correct |
| AIC-LOC-006 | "how many properties in nana chiloda" | 0 results with suggestions | Out of coverage handled, suggests nearby areas |

### 9.4 Budget, Price & Filters

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-BUD-001 | "properties between 20L and 50L" | Price in range | Correct filtering |
| AIC-BUD-002 | "properties with EMD under 2 lakhs" | EMD filtered | Correct logic |
| AIC-BUD-003 | "cheapest property in Paldi" | Cheapest in Paldi, no 35L cap applied | Superlative doesn't trigger cheap cap |
| AIC-BUD-004 | "cheap flat in Vatva" | Under 35L cap applied | 'cheap' triggers cap |
| AIC-BUD-005 | "show properties where loan is available" | Loan eligible properties | Relational filter works |
| AIC-BUD-006 | "show property with highest discount" | Sorted by discount desc | Sorting applied |

### 9.5 Property-Specific & Comparisons

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-PRP-001 | "Tell me about #891198" | Full dossier | Contains all sections, area, borrower info |
| AIC-PRP-002 | "Compare #891198 and #903008" | Side-by-side comparison | Both properties compared |
| AIC-PRP-003 | "Draft officer inquiry for #891198" | Inquiry pack | WhatsApp link, template, property details |
| AIC-PRP-004 | "Show ROI and rental yield for physical properties" | ROI matrix | Calculations shown |
| AIC-PRP-005 | "tell me about [bank_property_code]" | Property by code | Found via relational lookup |

### 9.6 Conversational & Multi-Turn

| TC ID | Query/Flow | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-CONV-001 | Show results → "tell me about the first one" | Resolves to first result | Uses history/auctionIds |
| AIC-CONV-002 | Show results → "compare these two" | Compares from context | Correct resolution |
| AIC-CONV-003 | Show results → "which one is cheapest" | Returns cheapest from pool | Correct analysis |
| AIC-CONV-004 | Show results → "show me other options" | Returns different properties | Excludes previous IDs |
| AIC-CONV-005 | Multi-turn with "give me 2 phicical" → "which one will you prefer give me one" | Returns 1 conviction pick | Full conversation flow works |

### 9.7 Calculators & Legal Guidance

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-CALC-001 | "if I buy a 40 lakh property how much money do I need on day 1" | Full breakdown | Shows EMD 4L, top-up 6L, day-1 10L, balance 30L, stamp duty 1.96L (female) |
| AIC-CALC-002 | "calculate payment for 60 lakh property" | Includes TDS | Shows 1% TDS = 60k (>=50L) |
| AIC-CALC-003 | "How do I submit the 10% EMD?" | EMD guide | Step by step process |
| AIC-CALC-004 | "Can I get a home loan on a bank auction property?" | Loan guide | Explains eligibility, process |
| AIC-CALC-005 | "stamp duty and 1% TDS above 50L under Sec 194-IA" | Tax guide | Correct sections and rates |
| AIC-CALC-006 | "DRT stay or redemption under Sec 13(8)" | Legal explanation | Correct legal info |

### 9.8 Edge Cases & Guardrails

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-EDGE-001 | "property in Vadodara" | Out of coverage message, 0 cards | Correct guardrail |
| AIC-EDGE-002 | "car auction" | Off-topic, 0 cards | Explains immovable focus |
| AIC-EDGE-003 | "flat in 500 rupees" | Unrealistic, 0 cards | Shows minimum price |
| AIC-EDGE-004 | "how many properties do you have" | Count summary, 0 cards | Correct response |
| AIC-EDGE-005 | "which banks do you have" | Bank list, 0 cards | Correct response |
| AIC-EDGE-006 | "in which area i should not buy property" | Avoidance advisory, 0 cards | Risk guidance provided |
| AIC-EDGE-007 | "asdfghjkl" | Handled gracefully | No crash, appropriate response |

### 9.9 Hinglish & Regional

| TC ID | Query | Expected | Validation |
| :-- | :-- | :-- | :-- |
| AIC-HIN-001 | "bina lafda wala ready kabja makan dikhao" | Physical residential properties | Hinglish understood |
| AIC-HIN-002 | "kaha pe property nahi lena chahiye" | Avoidance advisory | Understood |
| AIC-HIN-003 | "kitne property hai aapke paas" | Count summary | Understood |
| AIC-HIN-004 | "paldi me physical flat dikhao" | Physical flats in Paldi | Mixed language works |
| AIC-HIN-005 | "in nikol ketla property che" (Gujarati) | Count or properties | Regional language handled |

---

## 10. UI/UX Detailed Validation

### 10.1 Header & Navigation

| TC ID | Checkpoint | Expected Result | Priority |
| :-- | :-- | :-- | :-- |
| UI-HEAD-001 | Logo clickability | Clicking logo returns to homepage/catalog | P0 |
| UI-HEAD-002 | Search bar (desktop) | Visible, placeholder correct, focus state works | P0 |
| UI-HEAD-003 | Filters button | Visible, shows active count badge | P0 |
| UI-HEAD-004 | Compare button | Visible with count badge | P1 |
| UI-HEAD-005 | My Properties button | Visible with count badge | P0 |
| UI-HEAD-006 | AI Advisor button | Prominent, styled correctly | P0 |
| UI-HEAD-007 | Theme toggle | Switches light/dark mode, persists | P1 |
| UI-HEAD-008 | User menu (logged in) | Shows initials and name, clickable | P0 |
| UI-HEAD-009 | Admin buttons (admin only) | Admin Screen and Scraper visible only for admin | P0 |
| UI-HEAD-010 | Mobile header | Responsive, all key actions accessible | P0 |

### 10.2 Property Cards

| TC ID | Checkpoint | Expected Result | Priority |
| :-- | :-- | :-- | :-- |
| UI-CARD-001 | Card hover effect | Elevation/shadow changes on hover | P2 |
| UI-CARD-002 | Image display | First verified photo shown, lazy loading | P0 |
| UI-CARD-003 | Price formatting | Indian currency format (₹XX,XX,XXX) | P0 |
| UI-CARD-004 | Badges | Possession type, urgency badges colored correctly | P0 |
| UI-CARD-005 | Bookmark icon | Toggles on click (logged in), state reflects | P0 |
| UI-CARD-006 | Card click area | Clicking card opens detail view | P0 |
| UI-CARD-007 | Truncated text | Long titles/addresses truncated with ellipsis | P1 |

### 10.3 Filter Modal

| TC ID | Checkpoint | Expected Result | Priority |
| :-- | :-- | :-- | :-- |
| UI-FMOD-001 | Modal overlay | Click outside closes modal | P0 |
| UI-FMOD-002 | Category quick-jump | Smooth scroll to sections | P1 |
| UI-FMOD-003 | Corridor pills | Active state highlighted | P0 |
| UI-FMOD-004 | Multi-select | Can select multiple options | P0 |
| UI-FMOD-005 | Apply filters | Closes modal, results update | P0 |
| UI-FMOD-006 | Scroll behavior | Modal scrollable, header/footer fixed | P1 |

### 10.4 Property Detail View

| TC ID | Checkpoint | Expected Result | Priority |
| :-- | :-- | :-- | :-- |
| UI-PDP-001 | Sticky elements | Navigation/cards behave correctly on scroll | P1 |
| UI-PDP-002 | Image gallery | Thumbnails scrollable, active highlighted | P0 |
| UI-PDP-003 | Map responsiveness | Map resizes correctly | P1 |
| UI-PDP-004 | Section navigation | Smooth scroll to sections | P2 |
| UI-PDP-005 | Mobile layout | Stacks vertically, all content accessible | P0 |

### 10.5 AI Chat

| TC ID | Checkpoint | Expected Result | Priority |
| :-- | :-- | :-- | :-- |
| UI-AI-001 | Chat window open/close | Toggle works smoothly | P0 |
| UI-AI-002 | Message bubbles | User and AI messages styled differently | P1 |
| UI-AI-003 | Property cards in chat | Clickable, open detail view | P0 |
| UI-AI-004 | Typing indicator | Shows while processing | P2 |
| UI-AI-005 | Auto-scroll | Scrolls to latest message | P1 |
| UI-AI-006 | Predefined prompts | Clickable chips work | P2 |

### 10.6 Responsive Design

| TC ID | Breakpoint | Checkpoints | Expected Result |
| :-- | :-- | :-- | :-- |
| UI-RESP-001 | Mobile (375px) | Header, search, cards, filters | Stacked layout, mobile search bar shown, filters in modal |
| UI-RESP-002 | Mobile (414px) | Property detail, images | Images swipeable, sections stack, actions accessible |
| UI-RESP-003 | Tablet (768px) | Grid layout, filters | 2-column grid, filters accessible |
| UI-RESP-004 | Desktop (1024px+) | Full layout | All elements visible, optimal spacing |

---

## 11. Negative, Boundary & Security Testing

### 11.1 Input Validation

| TC ID | Test Case | Input | Expected Result | Priority |
| :-- | :-- | :-- | :-- | :-- |
| NEG-VAL-001 | Signup with short mobile | "123456789" (9 digits) | Error, cannot submit | P0 |
| NEG-VAL-002 | Signup with non-numeric mobile | "abcdefghij" | Error or cleaned/invalid | P0 |
| NEG-VAL-003 | Signup without first name | Empty firstName | Required field error | P0 |
| NEG-VAL-004 | Login with empty mobile | "" | Validation error | P0 |
| NEG-VAL-005 | Search with only spaces | "   " | Treated as empty, shows all results | P1 |
| NEG-VAL-006 | Price range invalid (min > max) | min=5000000, max=2000000 | Handled gracefully (no crash) | P1 |

### 11.2 API Security

| TC ID | Test Case | Request | Expected Result | Priority |
| :-- | :-- | :-- | :-- | :-- |
| SEC-API-001 | Access protected endpoint without token | GET /api/v1/auth/me | 401 Unauthorized | P0 |
| SEC-API-002 | Access protected endpoint with invalid token | GET /api/v1/auth/me with bad token | 401 Unauthorized | P0 |
| SEC-API-003 | Admin endpoint as regular user | Admin action without admin role | 403 Forbidden or blocked | P0 |
| SEC-API-004 | Image proxy with non-whitelisted URL | Malicious domain | 400 Bad Request | P0 |
| SEC-API-005 | SQL injection in search | `q=' OR '1'='1` | Sanitized, no SQL error, safe results | P0 |
| SEC-API-006 | XSS in chat message | `<script>alert(1)</script>` | Sanitized, no script execution | P0 |

### 11.3 Boundary Testing

| TC ID | Test Case | Input/Action | Expected Result | Priority |
| :-- | :-- | :-- | :-- | :-- |
| BOUND-001 | Price filter at boundaries | Exactly min/max values | Included correctly | P1 |
| BOUND-002 | Pagination last page | Navigate to last page | Correct items, no empty page issues | P1 |
| BOUND-003 | Very long search query | Long string | Handled without crash | P2 |
| BOUND-004 | Property with no images | Property with empty photos | Shows placeholder/no image gracefully | P1 |
| BOUND-005 | Property with missing fields | Incomplete data | Doesn't break UI, shows available data | P1 |

### 11.4 Error Handling

| TC ID | Test Case | Scenario | Expected Result | Priority |
| :-- | :-- | :-- | :-- | :-- |
| ERR-001 | Network error simulation | Disconnect network, try action | Graceful error message, no crash | P1 |
| ERR-002 | Invalid property ID in URL | Navigate to invalid ID | 404 or error page with message | P0 |
| ERR-003 | API returns error | Simulate 500 error | User-friendly error message | P1 |
| ERR-004 | Image fails to load | Broken image URL | Fallback/placeholder shown | P2 |

