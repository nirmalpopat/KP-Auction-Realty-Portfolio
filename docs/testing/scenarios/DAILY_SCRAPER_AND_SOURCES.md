# Daily Scraping Job & Data Source Test Cases

Part of the [test plan](../README.md). Automated in `backend/auctions/tests/daily_scraper/`.

The daily job (`run_daily_scraping`, scheduled 06:00 IST) pulls listings from eleven portals, filters them to
future Ahmedabad / AUDA auctions, enriches matches against the existing catalog, and upserts into SQLite.

| Portal | Feed | Ingests properties | Property ID prefix |
| :-- | :-- | :-- | :-- |
| baanknet.com | PSB Alliance JSON API (district 165) | Yes | `eauc_bnet_` |
| bankeauctions.com | C1 India DataTables API + HTML detail page | Yes | `eauc_bea_` |
| banksauctions.com | Next.js SSR flight data + cursor API + detail page | Yes | `eauc_bauct_` |
| foreclosureindia.com | OctoberCMS `onSearchAuctions` AJAX table (city 21) | Yes | `eauc_fci_` |
| findauction.in | Public listing pages + detail `<dl>` rows (borrower, address, notice and bank contact are members-only and not scraped) | Yes | `eauc_fa_` (older import: `eauc_`) |
| hecta.co | `api.hecta.co` `propertyList1` + `propertyDetailsById` JSON (borrower, officer contact and notices need an account and are not used) | Yes | `eauc_hecta_` (older import: `eauc_`) |
| eauctionsindia.com | `/search` + `/properties/<id>` HTML behind Cloudflare (`auctions/eauctionsindia_client.py`) | Yes, when `FLARESOLVERR_URL`, `EAUCTIONS_CURL_FILE` or `EAUCTIONS_COOKIE` is set; otherwise monitor only | `eauc_` |
| bankauctiondeals.com | `api.bankauctiondeals.com/api/v1/properties` JSON (Ahmedabad district, `status=UPCOMING`) | Yes, new properties only | `eauc_bad_` |
| auctiontiger.in | DataTables `get-auction-data` JSON (`global_search=ahmedabad`; no time of day, EMD defaults to 10%) | Yes, new properties only | `eauc_atg_` |
| bidbazaar.co | `/browse/gujarat/ahmedabad` cards + `/p/<id>` detail table, legal description and JSON-LD exact price | Yes, new properties only | `eauc_bbz_` |
| xpertauction.com | `/api/properties` search + `/api/properties/<id>` detail JSON (address, EMD) | Yes, new properties only | `eauc_xpa_` |

The last four are aggregators that republish other portals' auctions, with coarse localities (often the taluka),
no unit numbers and lender names that differ from the bank portals. Besides the strict matcher, each listing goes
through `catalog_dedup.aggregator_original`: stored records with the same reserve price (±500) and auction day
(±1) are candidates, and the listing enriches the one that has the same lender (or is also an insolvency seller),
narrowed by unit number and then named locality. A stored record whose bank is a placeholder (e.g. Debts Recovery
Tribunal) is accepted only on the same day with a shared locality or a non-round price. If several candidates
remain the listing is not added. BidBazaar listings whose "official portal" link is a stored record's URL enrich
that record directly. The property's own text (and pincode) decides the region, because aggregator city fields
can be the lender branch's city.

eauctionsindia.com is authoritative for its own `eauc_<id>` records: each run overwrites bank, borrower, price, EMD,
dates, description and notice from the live page. If the live bank differs from the stored one, the stored identity
came from a wrong cross-portal match, so its official bank code and surveyor photos are dropped. A listing that matches
another portal's property is linked to it (`deepIntelligence.eauctionsIndiaId`) instead of creating a duplicate; the
eauctionsindia id is never compared to other portals' auction ids, which are unrelated numbers.

findauction.in public listings carry no borrower or unit number, so besides the strict matcher a listing is linked
to a stored property from another portal when bank, reserve price, auction day (±1, portals disagree by a day) and a
named locality all agree and exactly one stored record fits. If several stored records fit (identical units in one
building), the listing is not added. After all portals run, the same rule plus the strict matcher consolidates
duplicates already in the catalog (`auctions/catalog_dedup.py`).

---

## 1. Live source check - one real property per portal

Scrapes **one** live property from every portal into the throwaway test database (never the real `db.sqlite3`)
and verifies it end to end. A failure means the portal is down, is blocking us, or changed its API/HTML.

```powershell
cd backend
$env:LIVE_SCRAPER_TESTS = "1"
python manage.py test auctions.tests.daily_scraper.test_live_one_property_per_source -v 2
```

CI runs it as the `live-source-smoke` job on every push, daily at 07:00 IST and on manual dispatch; it does not block deploys.
A one-property production-style run is also available: `python manage.py run_daily_scraping_job --source baanknet --limit 1 --dry-run`.

| TC ID | Source | Checks on the scraped property |
| :-- | :-- | :-- |
| SCR-LIVE-001 | baanknet.com | Listing API returns rows; 1 property ingested with no errors |
| SCR-LIVE-002 | bankeauctions.com | Same, including detail-page fetch |
| SCR-LIVE-003 | banksauctions.com | Same, including SSR + detail-page hydration |
| SCR-LIVE-004 | foreclosureindia.com | Same, against the current results-table layout |
| SCR-LIVE-005 | findauction.in | Listing index reachable and non-empty |
| SCR-LIVE-006 | eauctionsindia.com | Listing index non-empty; reported as **skipped** while Cloudflare returns 403 |
| SCR-LIVE-007 | bankauctiondeals.com | Same checks as SCR-LIVE-001 |
| SCR-LIVE-008 | auctiontiger.in | Same checks as SCR-LIVE-001 |
| SCR-LIVE-009 | bidbazaar.co | Same checks as SCR-LIVE-001, including detail-page fetch |
| SCR-LIVE-010 | xpertauction.com | Same checks as SCR-LIVE-001, including detail JSON |

For SCR-LIVE-001..004 and 007..010 every ingested property must have: matching `source`, title, bank, reserve price > 0, EMD > 0,
a possession type, an `https://` detail URL, a genuine Ahmedabad/AUDA locality, a parseable auction date today or later,
coordinates inside the Ahmedabad/Gandhinagar bounding box, a working `/api/v1/properties/<id>` detail and a tender-kit PDF.

## 2. Per-source parsing & ingestion (offline, every CI build)

Recorded-shape payloads in `backend/auctions/tests/scraper_fixtures.py` drive the real parser, filters, enrichment and upsert.

| TC ID | Scenario | Expected | Automated test (`test_sources_offline.py`) |
| :-- | :-- | :-- | :-- |
| SCR-SRC-001 | Baanknet listing: valid + past-dated + Surat | Only the future Ahmedabad listing ingested, physical possession, borrower and CDN notice PDF kept | `test_baanknet_ingests_future_ahmedabad_listing_only` |
| SCR-SRC-002 | bankeauctions Ahmedabad + Vadodara rows | Only Ahmedabad row; borrower, EMD deadline and notice PDF taken from detail page | `test_bankeauctions_ingests_listing_with_detail_page_fields` |
| SCR-SRC-003 | banksauctions valid + past + Rajkot | Only valid listing; detail-page address replaces shallow location | `test_banksauctions_ingests_ssr_listing_with_detail_address` |
| SCR-SRC-004 | foreclosureindia legacy table: valid + past + Bharuch + unpriced | Only the priced Ahmedabad listing; shop classified Commercial; EMD = 10% | `test_foreclosureindia_ingests_priced_listing_only` |
| SCR-SRC-005 | foreclosureindia current table (extra deadline column, dd-mm-YYYY, multi-line details) | Columns mapped by header; clean title `Flat in Nikol, Ahmedabad` | `test_foreclosureindia_current_table_layout` |
| SCR-SRC-006 | eAuctionsIndia index, no Cloudflare clearance configured | Links counted, nothing ingested | `test_eauctionsindia_without_clearance_only_counts_links` |
| SCR-SRC-014 | findauction: valid + past + machinery + Bhuj | Only the upcoming Ahmedabad property; detail-page times, borrower "Not Disclosed" | `test_findauction_ingests_upcoming_ahmedabad_property_only` |
| SCR-SRC-015 | findauction listing of a Hecta property (building spelled differently) | Linked by bank + price + day + locality, no duplicate | `test_findauction_listing_without_borrower_links_to_the_same_property` |
| SCR-SRC-016 | findauction listing fitting two stored units | Not added | `test_findauction_listing_matching_several_identical_units_is_not_added` |
| SCR-SRC-017 | Record from the earlier findauction import (`eauc_<id>`) | Price/schedule refreshed, member-only fields kept | `test_findauction_refreshes_record_from_the_earlier_import` |
| SCR-SRC-019 | Hecta: valid + past + Surat + shop with placeholder image | Upcoming Ahmedabad listings only; EMD from detail API, borrower "Not Disclosed", placeholder image skipped | `test_hecta_ingests_upcoming_ahmedabad_listings_with_public_fields_only` |
| SCR-SRC-020 | Record from the earlier Hecta import (`eauc_<id>`) | Price/date refreshed, title kept | `test_hecta_refreshes_record_from_the_earlier_import` |
| SCR-SRC-021 | Hecta listing of a property stored from foreclosureindia | Linked (`hectaId`), no duplicate | `test_hecta_listing_of_a_property_stored_from_another_portal_is_linked` |
| SCR-SRC-018 | Same flat on eAuctionsIndia + foreclosureindia (day differs by 1); Sanand listing fitting two units | Vatva pair merged; ambiguous Sanand records kept | `test_thin_listings_of_one_property_on_two_portals_are_consolidated` |
| SCR-SRC-007 | eAuctionsIndia returns 403 | Not treated as a job error | `test_cloudflare_blocked_eauctionsindia_is_not_an_error` |
| SCR-SRC-008 | Listing matches an existing property | Enriched (borrower, notice PDF), not duplicated | `test_existing_property_is_enriched_not_duplicated` |
| SCR-SRC-009 | Same listing scraped twice | Second run adds nothing | `test_rescraping_the_same_listing_is_idempotent` |
| SCR-SRC-010 | eAuctionsIndia: valid + past-dated + Bhuj | Only the future Ahmedabad listing; bank, borrower, possession, notice and detail URL from the property page | `test_eauctionsindia_ingests_upcoming_ahmedabad_listing_only` |
| SCR-SRC-011 | Existing `eauc_<id>` with placeholder bank, stale date, wrong locality, borrowed code + photos | Refreshed from the live page; borrowed bank code and Baanknet photos dropped | `test_eauctionsindia_refreshes_stale_own_record_and_drops_borrowed_identity` |
| SCR-SRC-012 | eAuctionsIndia listing of a property already ingested from Baanknet | Linked to the Baanknet record (borrower filled), no duplicate | `test_eauctionsindia_listing_of_another_portals_property_is_merged_not_duplicated` |
| SCR-SRC-013 | eAuctionsIndia id equals another portal's auction id | Separate property created; other record untouched | `test_eauctionsindia_id_colliding_with_another_portals_auction_id_is_not_merged` |

### Aggregator portals (`test_aggregator_sources.py`)

| TC ID | Scenario | Expected | Automated test |
| :-- | :-- | :-- | :-- |
| SCR-AGG-001 | Bank Auction Deals: valid + past + Surat + movable | Only the Ahmedabad property; UTC time converted to IST | `test_bankauctiondeals_ingests_upcoming_ahmedabad_properties_only` |
| SCR-AGG-002 | Bank Auction Deals listing of a stored property | Enriched (`bankAuctionDealsId`), no duplicate | `test_bankauctiondeals_listing_of_a_stored_property_enriches_it_instead_of_duplicating` |
| SCR-AGG-003 | AuctionTiger: valid + past + Kheda plot under an Ahmedabad branch + vehicle | Only the Ahmedabad flat; 11:00 AM, EMD 10% | `test_auctiontiger_ingests_upcoming_properties_located_in_ahmedabad` |
| SCR-AGG-004 | Same property on Bank Auction Deals and AuctionTiger in one run | One record carrying both portal ids | `test_same_property_on_two_aggregators_is_stored_once` |
| SCR-AGG-005 | BidBazaar republishing a stored bankeauctions listing + one new listing | Original enriched via its official-portal URL; new one added with detail-page bank, EMD, time | `test_bidbazaar_republished_listing_enriches_the_original_and_a_new_one_is_added` |
| SCR-AGG-006 | XpertAuction: valid + past + Andhra Pradesh | Only Ahmedabad; address and EMD from detail JSON | `test_xpertauction_ingests_listing_with_address_from_detail` |
| SCR-AGG-007 | Aggregator locality is the taluka, not the stored record's area | Matched on lender + price + day; enriched | `test_aggregator_taluka_locality_still_matches_the_stored_property` |
| SCR-AGG-008 | Stored record's bank is "Debts Recovery Tribunal" | Matched on same day + shared locality | `test_stored_record_with_placeholder_bank_matches_on_same_day_and_locality` |
| SCR-AGG-009 | Listing fits two stored units of one scheme (no unit number) | Not added | `test_listing_fitting_several_identical_stored_units_is_not_added` |
| SCR-AGG-010 | Different lender, same price and day | Added as a new property | `test_different_lender_at_the_same_price_and_day_is_a_new_property` |
| SCR-AGG-011 | Same aggregator scraped twice | Second run adds nothing | `test_rescraping_an_aggregator_adds_nothing_new` |

## 3. Job orchestration (offline, every CI build)

| TC ID | Scenario | Expected | Automated test (`test_job_orchestration.py`) |
| :-- | :-- | :-- | :-- |
| SCR-JOB-001 | Full run across all eleven portals | `SUCCESS`, per-source stats for all eleven, new properties visible in catalog API, audit run recorded | `test_full_run_covers_every_portal_and_records_audit` |
| SCR-JOB-002 | One portal raises while parsing | `COMPLETED_WITH_WARNINGS`, error names the portal, other portals still ingest | `test_one_failing_portal_does_not_stop_the_others` |
| SCR-JOB-003 | Portal unreachable (HTTP 503) | Visible as `scanned: 0` in `sourceStats` | `test_unreachable_portal_shows_up_as_zero_scanned` |
| SCR-JOB-004 | Dry run | Reports counts, writes no properties and no seen-ID cache; audit marked `dryRun` | `test_dry_run_reports_without_writing_properties_or_seen_cache` |
| SCR-JOB-005 | Real run after a dry run | Detail pages still fetched (dry run does not poison the cache) | `test_real_run_after_dry_run_still_fetches_detail_pages` |
| SCR-JOB-006 | Unchanged listing on next day | Detail page not re-fetched (seen-ID delta cache) | `test_unchanged_listing_skips_detail_page_on_next_run` |
| SCR-JOB-007 | Expired auctions in catalog | Deleted on real run, kept on dry run | `test_expired_auctions_are_removed_on_real_run_only` |
| SCR-JOB-008 | `--limit 1` | Exactly one property ingested per source | `test_limit_ingests_one_property_per_source` |
| SCR-JOB-009 | `--limit 1` pagination | Stops after the first page instead of all 14 | `test_limit_stops_listing_pagination_early` |
| SCR-JOB-010 | `run_daily_scraping_job` command | Accepts `--limit`, prints per-source stats and success line | `test_management_command_supports_limit_and_prints_source_stats` |
| SCR-JOB-011 | HTTP 429 from a portal | Backs off (Retry-After, max 30 s) and retries | `test_rate_limited_response_is_retried_after_backoff` |
| SCR-JOB-012 | Network errors | Three attempts, then raises | `test_network_errors_raise_after_three_attempts` |
| SCR-JOB-013 | Consecutive requests to one domain | Spaced 1.2-2.6 s apart; other domains not delayed | `test_requests_to_the_same_domain_are_spaced_out` |

## 4. Known gaps

- The job `status` stays `SUCCESS` when a portal returns zero listings (each scraper swallows its own fetch errors);
  watch `sourceStats` or the live check for silent outages.
- eauctionsindia.com cannot be scraped over plain HTTP: it needs a FlareSolverr container (`FLARESOLVERR_URL`) or a
  browser `cf_clearance` cookie, and Cloudflare may still challenge datacenter IPs such as CI runners.
- `DailyScraperTriggerView` / `DailyScraperStatusView` exist in `views.py` but are not routed in `urls.py`, so they are untested.
