"""
AuctionTiger (auctiontiger.net / auctiontiger.in) availability check.

Feed: `GET https://www.auctiontiger.in/get-auction-data/`, the DataTables JSON behind auctiontiger.in's
listing page (AuctionTiger's public listing site; robots.txt allows everything). `global_search=<city>` filters
server-side and the response states the filtered total. The bidding portal sarfaesi.auctiontiger.net carries
only a subset of these auctions and is not used.

    python scripts/platform_checks/check_auctiontiger.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main

PLATFORM = "AuctionTiger"
WEBSITE = "auctiontiger.net"
API = "https://www.auctiontiger.in/get-auction-data/"
COLUMNS = ("id", "bank", "asset", "city", "state", "price_display", "date_formatted", "action")
PAGE_SIZE = 100
MAX_PAGES = 10
NON_PROPERTY = ("vehicle", "machinery", "gold", "scrap", "shares", "hypothecat")


def params(city: str, start: int) -> dict:
    p = {"draw": 1, "start": start, "length": PAGE_SIZE, "search[value]": city, "search[regex]": "false",
         "global_search": city, "order[0][column]": 6, "order[0][dir]": "asc"}
    for i, name in enumerate(COLUMNS):
        p[f"columns[{i}][data]"] = name
        p[f"columns[{i}][searchable]"] = "true"
        p[f"columns[{i}][orderable]"] = "true"
    return p


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"GET {API}?global_search={result.city}"
    headers = {"X-Requested-With": "XMLHttpRequest", "Accept": "application/json, text/javascript, */*; q=0.01",
               "Referer": "https://www.auctiontiger.in/"}
    rows, filtered = [], 0
    for page in range(MAX_PAGES):
        resp = client.get(API, params=params(result.city, page * PAGE_SIZE), headers=headers)
        resp.raise_for_status()
        payload = resp.json()
        filtered = int(payload.get("recordsFiltered") or 0)
        batch = payload.get("data") or []
        rows.extend(batch)
        if not batch or len(rows) >= filtered:
            break

    matches, skipped, other_text = [], 0, 0
    for row in rows:
        if str(row.get("city") or "").strip().lower() != result.city:
            continue
        asset = " ".join(str(row.get("asset") or "").split())
        if any(w in asset.lower() for w in NON_PROPERTY):
            skipped += 1
            continue
        try:
            auction_day = datetime.strptime(str(row.get("date")).strip(), "%d %B %Y").date()
        except ValueError:
            continue
        if auction_day < date.today():
            continue
        other_text += result.city not in asset.lower()
        matches.append((auction_day, row, asset))

    result.total_found = len(matches)
    result.notes.append(f"site matched {filtered} listings for '{result.city}'; {len(matches)} upcoming properties "
                        f"with city = {result.city} ({skipped} movable/vehicle lots skipped)")
    if other_text:
        result.notes.append(f"{other_text} of them do not mention {result.city} in the property description; "
                            "the city field may be the lender branch's city")
    for auction_day, row, asset in sorted(matches, key=lambda x: x[0])[:limit]:
        result.listings.append(Listing(
            title=asset[:120],
            url=f"https://www.auctiontiger.in/details-page/{row.get('id')}/",
            reserve_price=float(row.get("price") or 0) or None,
            auction_date=auction_day.strftime("%d-%m-%Y"),
            location=f"{row.get('city')}, {str(row.get('state') or '').title()}",
            bank=str(row.get("bank") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
