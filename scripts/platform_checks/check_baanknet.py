"""
BAANKNET (baanknet.com) availability check.

Feed: PSB Alliance JSON listing API `POST /api/v1/auction/detail/auction-listing`, filtered by district id.

    python scripts/platform_checks/check_baanknet.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime, timedelta

from _common import Listing, PoliteClient, CheckResult, main

PLATFORM = "BAANKNET"
WEBSITE = "baanknet.com"
IN_DAILY_JOB = True
API = "https://baanknet.com/api/v1/auction/detail/auction-listing"
DISTRICT_IDS = {"ahmedabad": 165}
PAGE_SIZE = 50
MAX_PAGES = 10
NON_PROPERTY = ("machine", "vehicle", "plant", "gold", "scrap", "shares", "receivable")


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"POST {API} (districtId)"
    district = DISTRICT_IDS.get(result.city)
    if district is None:
        raise ValueError(f"no Baanknet district id known for '{result.city}' (known: {', '.join(DISTRICT_IDS)})")

    hits = []
    for page in range(1, MAX_PAGES + 1):
        resp = client.post(API, json={"search": {"districtId": district}, "page": page, "limit": PAGE_SIZE},
                           headers={"Accept": "application/json", "Content-Type": "application/json"})
        resp.raise_for_status()
        data = resp.json().get("data") or {}
        hits.extend(data.get("data") or [])
        if page >= (data.get("totalPages") or 1):
            break

    upcoming, skipped = [], 0
    for hit in hits:
        src = hit.get("_source") or {}
        if any(w in str(src.get("propertyHeading") or "").lower() for w in NON_PROPERTY):
            skipped += 1
            continue
        try:
            start = datetime.fromisoformat(str(src.get("auctionFrom")).replace("Z", "+00:00")) + timedelta(hours=5, minutes=30)
        except ValueError:
            continue
        if start.date() >= date.today():
            upcoming.append((start, src))

    result.total_found = len(upcoming)
    result.notes.append(f"{len(hits)} listings in the district, {skipped} non-property (machinery etc.) skipped, "
                        f"{len(upcoming)} properties with an auction date today or later")
    for start, src in sorted(upcoming, key=lambda x: x[0])[:limit]:
        result.listings.append(Listing(
            title=str(src.get("propertyHeading") or src.get("propertySubType") or "Property").strip(),
            url=f"https://baanknet.com/auction-detail/{src.get('auctionId')}",
            reserve_price=float(src.get("reservePrice") or 0) or None,
            auction_date=start.strftime("%d-%m-%Y %I:%M %p"),
            location=str(src.get("address") or src.get("locality") or "").strip()[:120],
            bank=str(src.get("propertyBankName") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check, in_daily_job=IN_DAILY_JOB)
