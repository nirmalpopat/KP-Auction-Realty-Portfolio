# User Journey Test Cases

Part of the [test plan](../README.md); environment, test data and roles are defined there.
Each journey is automated as one module in `backend/auctions/tests/user_journeys/` (`test_j01_*` .. `test_j04_*`), with step IDs noted inline.

---

## 7. Detailed User Journeys

### Journey J-01: Complete Property Discovery (Guest User)

**Goal:** Guest user discovers suitable property from scratch  
**Duration:** ~5-10 minutes  
**Success Criteria:** User finds relevant property and views full details

| Step | Action | Details to Verify | Expected Result | Pass/Fail |
| :-- | :-- | :-- | :-- | :-- |
| **J-01-01** | Land on homepage | URL, load time, layout | Homepage loads within 3s, hero banner visible, 52 properties shown | ☐ |
| **J-01-02** | Understand platform | Read hero banner | Banner explains SARFAESI & DRT, shows KP Auction Realty branding | ☐ |
| **J-01-03** | Browse initial results | Scan property cards | Cards show all key info, images load, prices formatted in INR | ☐ |
| **J-01-04** | Filter by location | Open filters → Select West Prime corridor | Results filter to Paldi/Navrangpura area, count updates | ☐ |
| **J-01-05** | Refine by budget | Set price range 20L-40L | Properties in range shown, filter pills appear | ☐ |
| **J-01-06** | Refine by possession | Select Physical Possession | Only physical properties remain | ☐ |
| **J-01-07** | Sort results | Change sort to "Price: Low to High" | Order changes correctly | ☐ |
| **J-01-08** | Open property detail | Click first matching card | Detail view opens smoothly, all sections load | ☐ |
| **J-01-09** | Review property thoroughly | Check all sections | Price, EMD, dates, location, bank, AI due diligence all visible | ☐ |
| **J-01-10** | Check images and map | View gallery and GIS map | Images load, map shows correct location with pin | ☐ |
| **J-01-11** | Review legal docs | Check documents section | Notice PDF/link available | ☐ |
| **J-01-12** | Return to search results | Go back to catalog | Filters and sort preserved, same position/context maintained | ☐ |

### Journey J-02: End-to-End Investor Flow (Registered User)

**Goal:** Registered user researches, shortlists, and prepares to bid  
**Duration:** ~15-20 minutes  
**Success Criteria:** User shortlists properties and downloads tender kit

| Step | Action | Details to Verify | Expected Result | Pass/Fail |
| :-- | :-- | :-- | :-- | :-- |
| **J-02-01** | Sign up/Login | Auth flow | Successfully authenticated, user profile created/loaded | ☐ |
| **J-02-02** | Use AI for initial search | AI Chat: "Show me physical residential under 35 lakhs in Ahmedabad" | Relevant results returned with property cards | ☐ |
| **J-02-03** | Review AI recommendations | Check results | Properties match criteria, AI provides reasoning | ☐ |
| **J-02-04** | Shortlist promising properties | Click bookmark on 3 properties | All shortlisted, count shows 3 in navbar | ☐ |
| **J-02-05** | Use traditional filters for comparison | Apply filters manually | Can browse with filters while logged in | ☐ |
| **J-02-06** | View property detail deeply | Open shortlisted property | Full dossier visible, all details accurate | ☐ |
| **J-02-07** | Check AI Due Diligence | Review advantages/risks | Investment score shown, risks clearly listed | ☐ |
| **J-02-08** | View 360° tour (if available) | Check tour section | Tour loads and is navigable | ☐ |
| **J-02-09** | Calculate costs | Ask AI: "How much money needed on day 1 for 30 lakh property" | Correct calculation (EMD 10%, top-up 15%, etc.) | ☐ |
| **J-02-10** | Download tender kit | Click download button | PDF downloads successfully, opens correctly | ☐ |
| **J-02-11** | Review My Properties | Click My Properties in navbar | All 3 shortlisted shown with full info | ☐ |
| **J-02-12** | Check profile | Open user profile | Profile data correct, activity logged | ☐ |

### Journey J-03: AI-Powered Research & Comparison

**Goal:** User leverages AI for complex research  
**Duration:** ~10-15 minutes  
**Success Criteria:** AI handles multi-turn conversation correctly

| Step | Action | Details to Verify | Expected Result | Pass/Fail |
| :-- | :-- | :-- | :-- | :-- |
| **J-03-01** | Open AI Advisor | Click AI Advisor button | Chat window opens with greeting/prompts | ☐ |
| **J-03-02** | Search with typo | Type "Show me 2 phicical properties" | AI corrects typo, returns 2 physical properties | ☐ |
| **J-03-03** | Ask for comparison | "Compare these two" | Compares the 2 properties side by side with details | ☐ |
| **J-03-04** | Ask for dossier | "Tell me about the first one" | Detailed dossier with all info, borrower, etc. | ☐ |
| **J-03-05** | Draft inquiry | "Draft whatsapp inquiry for the first one" | Inquiry pack with template, WA link generated | ☐ |
| **J-03-06** | Legal question | "Can I get home loan on auction property?" | Detailed legal answer with rules/process | ☐ |
| **J-03-07** | Tax calculation | "Stamp duty and TDS for 60 lakh property" | Correct calculations (1% TDS applies) | ☐ |
| **J-03-08** | Budget consultation | "I have 40 lakhs what should I buy" | AI checks DB, gives advice, asks clarifying questions (no cards) | ☐ |
| **J-03-09** | Implicit goal | "Flat for family in peaceful area with no legal headache" | Filters to physical residential, gives advice | ☐ |
| **J-03-10** | Out of coverage | "Property in Vadodara" | Correctly says out of coverage, suggests Ahmedabad areas | ☐ |

### Journey J-04: Admin Management Flow

**Goal:** Admin manages users and platform  
**Duration:** ~10 minutes  
**Success Criteria:** Admin can view users, assign properties, use scraper

| Step | Action | Details to Verify | Expected Result | Pass/Fail |
| :-- | :-- | :-- | :-- | :-- |
| **J-04-01** | Admin login | Login with 9999999999 | Admin authenticated, admin UI elements visible | ☐ |
| **J-04-02** | Open Admin Screen | Click Admin Screen button | Full admin panel loads | ☐ |
| **J-04-03** | View users | Go to Users section | All users listed with details | ☐ |
| **J-04-04** | Inspect user | Click on a registered user | User details, assigned properties, activity history shown | ☐ |
| **J-04-05** | Assign property | Assign a property to user | Assignment successful, reflected in user's profile | ☐ |
| **J-04-06** | Verify assignment from user side | Login as that user, check My Properties | Assigned property visible | ☐ |
| **J-04-07** | Open scraper console | Click Scraper button | Console drawer opens | ☐ |
| **J-04-08** | Run scraper | Click Run Delta Crawl | Logs stream, shows progress steps | ☐ |
| **J-04-09** | Check console output | Monitor logs | Shows initialization, verification, completion messages | ☐ |
| **J-04-10** | Close admin screen | Exit admin panel | Returns to main catalog | ☐ |

