# Bank Auction Intelligence Platform - Test Plan

**Document Version:** 2.0  
**Last Updated:** November 1, 2026  
**Prepared For:** QA Team  
**Platform:** KP Auction Realty - Bank Auction Intelligence Platform  
**Test Environment:** Local Django Dev Server (Port 8001) + Frontend  
**Test Type:** Manual + API Testing  

---

## Test Case Folders

| Folder | Contents | Automated in |
| :-- | :-- | :-- |
| [`scenarios/`](scenarios/TEST_SCENARIOS.md) | Feature test cases (§6), API (§8), AI Chat Advisor matrix (§9), UI/UX (§10), negative / boundary / security (§11) | `backend/auctions/tests/scenarios/` and `backend/auctions/tests/test_ai_advisor.py` |
| [`scenarios/`](scenarios/DAILY_SCRAPER_AND_SOURCES.md) | Daily scraping job & all six data sources, incl. the live one-property-per-source check (SCR-*) | `backend/auctions/tests/daily_scraper/` |
| [`user-journeys/`](user-journeys/USER_JOURNEYS.md) | End-to-end journeys J-01 .. J-04 (§7) | `backend/auctions/tests/user_journeys/` |

Automated test names carry the test case IDs from these documents (`TC-*`, `API-*`, `AIC-*`, `NEG-*`, `SEC-*`, `BOUND-*`, `J-*`). UI-only cases (layout, lightbox, responsive, map rendering) remain manual.

## Contents of this document

- [1. Objectives](#1-objectives)
- [2. Test Scope](#2-test-scope)
- [3. Test Environment & Setup](#3-test-environment--setup)
- [4. Test Data](#4-test-data)
- [5. Roles & Permissions](#5-roles--permissions)
- [12. Regression Test Suite](#12-regression-test-suite)
- [13. Defect Reporting Template](#13-defect-reporting-template)
- [14. Test Execution Tracker](#14-test-execution-tracker)

---

## 1. Objectives

- Validate end-to-end user flows for all user types (Guest, Registered User, Admin)
- Validate property discovery, filtering, and detail view accuracy
- Validate AI Chat Advisor's natural language processing, typo tolerance, and domain logic
- Validate authentication flows and user property management
- Validate tender kit generation and download
- Validate admin operations
- Validate API contracts and data integrity
- Identify UI/UX issues and edge cases

---

## 2. Test Scope

### In Scope
| Module | Details |
| :-- | :-- |
| **Home/Catalog** | Property listing, hero banner, stats, grid/map view, sorting |
| **Search & Filters** | Keyword search, dropdowns, corridor filters, multi-select filters, price range, timeline filters |
| **Property Details** | Image gallery, GIS map, 360° tour, street view, AI due diligence, documents, contact, tender kit |
| **Authentication** | Mobile-based signup/login, admin login, profile management |
| **My Properties** | Shortlist/save, remove, view saved properties |
| **AI Chat Advisor** | Natural language search, comparisons, dossiers, calculators, legal guidance, typo tolerance |
| **Admin Panel** | User management, property assignment, scraper console |
| **APIs** | All v1 and v0 endpoints |
| **Responsive Design** | Mobile, tablet views |

### Out of Scope
- Capacitor native app builds (Android/iOS)
- Actual payment gateway integration
- Real SMS/OTP delivery
- Third-party bank portal authentication
- Production deployment testing

---

## 3. Test Environment & Setup

| Component | Details |
| :-- | :-- |
| **OS** | Windows 10/11 |
| **Backend** | Django 4.2+ running on `http://localhost:8001` |
| **Frontend** | Served via Django/static files from `frontend/public/` |
| **Database** | SQLite (`backend/db.sqlite3`) |
| **Browsers** | Chrome (latest), Firefox (latest), Edge (latest) |
| **Tools** | Browser DevTools, Postman/Thunder Client, Network Inspector |

### Pre-Test Setup Steps
1. Navigate to `E:\Projects\Bank Auction\repo\backend`
2. Run migrations: `python manage.py migrate`
3. Load properties: `python manage.py load_properties` (should load 52 properties)
4. Start server: `python manage.py runserver 0.0.0.0:8001` or use `start.bat`
5. Open browser and navigate to `http://localhost:8001/`
6. Verify 52 properties are loaded via `/api/v1/health`

---

## 4. Test Data

| Data Type | Details |
| :-- | :-- |
| **Total Properties** | 52 verified properties (Ahmedabad) |
| **Test Auction IDs** | `891198`, `903008`, `902190`, `1807514`, `1807506`, `5128585`, `1819884` |
| **Test Mobile (User)** | Use a valid 10-digit number (e.g., `9876543210`) |
| **Admin Mobile** | `9999999999` (auto-created) |
| **Test Localities** | Paldi, Navrangpura, Vatva, Nikol, Bopal, Gota, Maninagar, Naroda |
| **Test Banks** | Bank of Baroda, Punjab National Bank, Union Bank of India, SBI, etc. |

---

## 5. Roles & Permissions

| Role | Authentication | Permissions |
| :-- | :-- | :-- |
| **GUEST** | None | Browse catalog, search/filter, view property details, use AI chat, view maps/images |
| **REGISTERED USER** | Mobile login (OTP bypassed) | All GUEST permissions + shortlist/save properties, view "My Properties", manage profile, view activity history |
| **ADMIN** | Admin login with `9999999999` | All USER permissions + access Admin Screen, view all users, assign properties, access scraper console |


## 12. Regression Test Suite

Run these critical tests after any changes to ensure core functionality isn't broken.

### Critical Path Regression

| TC ID | Test Case | Priority | Notes |
| :-- | :-- | :-- | :-- |
| REG-001 | Homepage loads with properties | P0 | Core functionality |
| REG-002 | Search by auction ID works | P0 | Primary search method |
| REG-003 | Property detail view opens correctly | P0 | Core flow |
| REG-004 | Filters apply correctly | P0 | Key feature |
| REG-005 | User login/signup works | P0 | Authentication |
| REG-006 | Shortlist functionality works | P0 | User feature |
| REG-007 | AI chat basic search works | P0 | Key differentiator |
| REG-008 | Tender kit download works | P0 | Business critical |
| REG-009 | Admin login works | P0 | Admin access |
| REG-010 | API health endpoint returns 200 | P0 | System health |

### Data Integrity Regression

| TC ID | Test Case | Priority | Notes |
| :-- | :-- | :-- | :-- |
| REG-011 | Property count matches DB | P0 | Data accuracy |
| REG-012 | Prices formatted correctly | P0 | Financial data |
| REG-013 | Dates displayed correctly | P0 | Auction dates |
| REG-014 | Only verified photos shown in cards | P0 | Image quality gate |
| REG-015 | Physical/Symbolic correctly labeled | P0 | Critical classification |

---

## 13. Defect Reporting Template

When logging defects, use this template:

```text
Defect ID: DEF-XXX
Title: [Short description]
Module: [Homepage/Catalog/Detail/Auth/AI Chat/Admin/API]
Severity: [Critical/High/Medium/Low]
Priority: [P0/P1/P2/P3]
Environment: [Browser/OS/URL]
Preconditions: [What needs to be set up]
Steps to Reproduce:
1. ...
2. ...
3. ...

Expected Result: [What should happen]
Actual Result: [What actually happens]
Screenshots/Video: [Attach if UI issue]
Console Errors: [If any]
API Request/Response: [If API issue]
Test Case ID: [Reference TC ID]
```

**Severity Guidelines:**
- **Critical:** System crash, data loss, security breach, core functionality broken
- **High:** Major feature not working, incorrect financial data
- **Medium:** Feature partially working, UI issues affecting usability
- **Low:** Cosmetic issues, minor UI glitches

---

## 14. Test Execution Tracker

### Test Execution Summary
| Module | Total TCs | Passed | Failed | Blocked | Not Executed | Pass % |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Homepage & Catalog | 7 | ☐ | ☐ | ☐ | ☐ | 0% |
| Search | 7 | ☐ | ☐ | ☐ | ☐ | 0% |
| Filters | 16 | ☐ | ☐ | ☐ | ☐ | 0% |
| Property Detail | 18 | ☐ | ☐ | ☐ | ☐ | 0% |
| Authentication | 13 | ☐ | ☐ | ☐ | ☐ | 0% |
| My Properties | 7 | ☐ | ☐ | ☐ | ☐ | 0% |
| Admin | 9 | ☐ | ☐ | ☐ | ☐ | 0% |
| API Tests | 32 | ☐ | ☐ | ☐ | ☐ | 0% |
| AI Chat | 49 | ☐ | ☐ | ☐ | ☐ | 0% |
| UI/UX | 31 | ☐ | ☐ | ☐ | ☐ | 0% |
| Negative/Security | 19 | ☐ | ☐ | ☐ | ☐ | 0% |
| **TOTAL** | **208** | **0** | **0** | **0** | **208** | **0%** |

### Execution Notes
- Execute smoke tests (P0) first
- Run AI chat tests after loading test data
- Test in Chrome first, then other browsers
- Document all defects with screenshots
- Retest failed cases after fixes

---

**END OF DOCUMENT**
