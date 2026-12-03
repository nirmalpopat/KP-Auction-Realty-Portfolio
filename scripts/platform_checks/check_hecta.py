"""
Hecta (hectahq.com / hecta.co) availability check.

Feed: `GET https://api.hecta.co/api/propertyList1?query=<city>`, the JSON API hecta.co's own web app calls.
hectahq.com is the company site; the listings live on hecta.co.

    python scripts/platform_checks/check_hecta.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "Hecta"
WEBSITE = "hectahq.com"
IN_DAILY_JOB = True
API = "https://api.hecta.co/api/propertyList1"
# Public key embedded in hecta.co's web app; same one the daily job sends.
HEADERS = {
    "accept": "application/json, text/plain, */*",
    "apikey": "65A53B7C46B23954CF97E2F9D8C5C",
    "origin": "https://hecta.co",
    "referer": "https://hecta.co/",
}
MAX_PAGES = 5
NON_PROPERTY = ("vehicle", "machinery", "plant", "gold", "scrap", "shares", "receivable")


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"GET {API}?query={result.city}"
    rows, seen = [], set()
    for page in range(1, MAX_PAGES + 1):
        resp = client.get(API, headers=HEADERS, params={
            "query": result.city, "type": "published", "sortBy": "closing_soon", "propertyType": "", "page": page,
        })
        resp.raise_for_status()
        batch = [r for r in (resp.json() or {}).get("data") or [] if (r.get("prop_id") or r.get("id")) not in seen]
        if not batch:
            break
        seen.update(r.get("prop_id") or r.get("id") for r in batch)
        rows.extend(batch)

    matches = []
    for row in rows:
        kind = f"{row.get('categories') or ''} {row.get('title') or ''}".lower()
        if str(row.get("city") or "").lower() != result.city or any(w in kind for w in NON_PROPERTY):
            continue
        try:
            auction_day = datetime.fromisoformat(str(row.get("date")).replace("Z", "").split(".")[0]).date()
        except ValueError:
            continue
        if auction_day >= date.today():
            matches.append((auction_day, row))

    result.total_found = len(matches)
    result.notes.append(f"read {len(rows)} listings for '{result.city}' over {min(page, MAX_PAGES)} page(s); "
                        f"{len(matches)} upcoming properties in the city")
    for auction_day, row in sorted(matches, key=lambda x: x[0])[:limit]:
        result.listings.append(Listing(
            title=" ".join(str(row.get("title") or row.get("categories") or "Property").split()),
            url=f"https://hecta.co/property/{row.get('slug')}" if row.get("slug") else "https://hecta.co/",
            reserve_price=parse_price(row.get("reserve_price")),
            auction_date=auction_day.strftime("%d-%m-%Y"),
            location=" ".join(str(row.get("address") or row.get("city") or "").split())[:120],
            bank=str(row.get("bank") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check, in_daily_job=IN_DAILY_JOB)
