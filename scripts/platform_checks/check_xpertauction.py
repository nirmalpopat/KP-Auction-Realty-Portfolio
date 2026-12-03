"""
XpertARC / XpertAuction (xpertauction.com) availability check.

Feed: `GET https://www.xpertauction.com/api/properties?upcoming=1&search_text=<city>`, the JSON API its
property page calls (the page filters by city through search_text; a `city` parameter is ignored).

    python scripts/platform_checks/check_xpertauction.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "XpertARC / XpertAuction"
WEBSITE = "xpertauction.com"
API = "https://www.xpertauction.com/api/properties"
PAGE_SIZE = 50
MAX_PAGES = 10


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"GET {API}?upcoming=1&search_text={result.city}"
    rows, total = [], 0
    for page in range(1, MAX_PAGES + 1):
        resp = client.get(API, params={"page_no": page, "page_size": PAGE_SIZE, "sort_type": 3, "upcoming": 1,
                                       "search_text": result.city.title()})
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            raise ValueError(f"API answered ok=false: {str(payload)[:200]}")
        rows.extend(payload.get("data") or [])
        meta = payload.get("meta") or {}
        total = int(meta.get("totalRows") or 0)
        if page >= int(meta.get("totalPages") or 1):
            break

    matches = []
    for row in rows:
        if str(row.get("city") or "").strip().lower() != result.city:
            continue
        try:
            auction_day = datetime.fromisoformat(str(row.get("auctionDateRaw")).replace("Z", "+00:00")).date()
        except ValueError:
            continue
        if auction_day >= date.today():
            matches.append(row)

    result.total_found = len(matches)
    result.notes.append(f"search returned {total} upcoming listings; {len(matches)} located in {result.city}")
    for row in matches[:limit]:
        result.listings.append(Listing(
            title=str(row.get("displayName") or row.get("propertyName") or "Property").strip(),
            url=f"https://www.xpertauction.com/property/{row.get('slug')}" if row.get("slug") else "https://www.xpertauction.com/property",
            reserve_price=parse_price(row.get("reservePrice")),
            auction_date=str(row.get("auctionDate") or ""),
            location=str(row.get("location") or "").strip(),
            bank=str(row.get("clientName") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
