"""
Bank Auction Deals (bankauctiondeals.com) availability check.

Feed: `GET https://api.bankauctiondeals.com/api/v1/properties?state=<state>&district=<city>&status=UPCOMING`,
the JSON API its listing pages call. Anonymous requests get every listing field except the premium-only
filters (possession status, risk level), which are not used. The HTML category pages only embed the first
12 listings, so they are not used either.

    python scripts/platform_checks/check_bankauctiondeals.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "Bank Auction Deals"
WEBSITE = "bankauctiondeals.com"
API = "https://api.bankauctiondeals.com/api/v1/properties"
CITY_STATES = {"ahmedabad": "gujarat", "gandhinagar": "gujarat", "vadodara": "gujarat", "surat": "gujarat", "rajkot": "gujarat"}
PER_PAGE = 100
MAX_PAGES = 20
HEADERS = {"Origin": "https://bankauctiondeals.com", "Referer": "https://bankauctiondeals.com/"}
NON_PROPERTY = ("movable", "vehicle", "car ", "machinery", "gold", "inventory", "scrap", "shares")


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    state = CITY_STATES.get(result.city)
    if state is None:
        raise ValueError(f"no state known for '{result.city}' (known: {', '.join(CITY_STATES)})")
    result.feed = f"GET {API}?state={state}&district={result.city}&status=UPCOMING"

    items, total = [], 0
    for page in range(1, MAX_PAGES + 1):
        resp = client.get(API, headers=HEADERS, params={"state": state, "district": result.city, "status": "UPCOMING",
                                                        "page": page, "per_page": PER_PAGE})
        resp.raise_for_status()
        payload = resp.json()
        items.extend(payload.get("items") or [])
        total = int(payload.get("total") or 0)
        if page >= int(payload.get("pages") or 1):
            break
    if len(items) < total:
        result.notes.append(f"read {len(items)} of {total} results (page cap {MAX_PAGES})")

    matches, skipped = [], 0
    for item in items:
        if str(item.get("district") or "").strip().lower() != result.city:
            continue
        kind = " ".join(str(item.get(k) or "") for k in ("property_type", "property_subtype", "title")).lower()
        if any(w in kind for w in NON_PROPERTY):
            skipped += 1
            continue
        try:
            auction_day = datetime.fromisoformat(str(item.get("auction_date")).replace("Z", "+00:00")).date()
        except ValueError:
            continue
        if auction_day >= date.today():
            matches.append((auction_day, item))

    result.total_found = len(matches)
    result.notes.append(f"API reported {total} upcoming listings for the search; {len(matches)} properties in "
                        f"{result.city} district ({skipped} movable/vehicle lots skipped)")
    for auction_day, item in sorted(matches, key=lambda x: x[0])[:limit]:
        slug = item.get("slug")
        result.listings.append(Listing(
            title=" ".join(str(item.get("title") or "Property").split()),
            url=f"https://bankauctiondeals.com/properties/{slug}" if slug else "https://bankauctiondeals.com/auction",
            reserve_price=parse_price(item.get("reserve_price")),
            auction_date=auction_day.strftime("%d-%m-%Y"),
            location=", ".join(str(item.get(k)) for k in ("locality", "district") if item.get(k)),
            bank=str(item.get("bank_name") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
