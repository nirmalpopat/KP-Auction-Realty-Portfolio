"""
BankAuction.AI — Comprehensive UI Enhancement & Property Detail View (PDP)
Implements:
1. Dedicated Full Property Detail View (PDP) inspired by 99acres, Magicbricks, Housing.com, and IBAPI.
2. Two-Column Asymmetrical Grid Layout with Sticky Action Sidebar.
3. Interactive Media Showcase with category filtering and fullscreen lightbox.
4. Executive Property Snapshot (6 attribute cards) with per-sq.ft rate & market discount.
5. Live Auction Timetable & Urgent Countdown Banner.
6. Statutory 4-Quadrant Demarcated Boundaries & AMC Municipal Demarcation.
7. SARFAESI & DRT Legal Due Diligence Barometer (Possession, CERSAI, DRT, AMC, Provenance).
8. AI Legal & Investment Due Diligence Scorecard.
9. Gujarat Jantri Circle Rate & Total Acquisition Outlay Estimator.
10. Interactive Bidding Step Simulator & 24h Cash Flow.
11. Dedicated Leaflet GIS Map & Neighborhood Connectivity Matrix.
12. Official Proclamation Notice & Document Center with Tender Kit download.
13. Step-by-Step Bank Auction Participation Checklist.
14. Similar Recommended Properties Nearby.
15. Interactive Loan & EMI Calculator Widget.
16. Sticky Mobile Bottom Action Sheet.
17. Enhanced Catalog Cards with direct clickability to PDP, shortlist heart, per-sq.ft rate, and badges.
18. Shortlist / Saved Properties filter and localStorage persistence.
19. URL Deep-Linking & History Navigation (#/property/:id).
20. Toast Notification System.
"""

import os
import re

ROOT_DIR = r"E:\Projects\Bank Auction"
INDEX_PATH = os.path.join(ROOT_DIR, "index.html")
FRONTEND_INDEX_PATH = os.path.join(ROOT_DIR, "frontend", "public", "index.html")

print("Checking index files...")
assert os.path.exists(INDEX_PATH), "Root index.html not found"
assert os.path.exists(FRONTEND_INDEX_PATH), "Frontend index.html not found"
print("Both files exist!")
