"""
MSTC Auctions / MSTC India (mstcindia.co.in) availability check.

Feed: `GET /mstcwebservice/Service.svc/getScrollMsg/<office>`, the JSON behind
/content/Forthcoming_e_Auctions_For_All_regions.aspx. These are MSTC's own forthcoming e-auctions (general
lots, RVSF vehicle scrapping, hazardous waste), not bank property auctions; bank property on MSTC is covered
by check_mstcecommerce.py and check_ibapi.py.

    python scripts/platform_checks/check_mstcindia.py [--city ahmedabad] [--limit 5] [--json]
"""
from _common import NOT_A_LISTING_SITE, PoliteClient, CheckResult, main

PLATFORM = "MSTC Auctions (MSTC India)"
WEBSITE = "mstcindia.co.in"
FEED = "https://www.mstcindia.co.in/mstcwebservice/Service.svc/getScrollMsg/{office}"
CITY_OFFICES = {"ahmedabad": "VAD", "gandhinagar": "VAD", "vadodara": "VAD", "surat": "VAD", "rajkot": "VAD"}


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    office = CITY_OFFICES.get(result.city, "HO")
    url = FEED.format(office=office)
    result.feed = f"GET {url}"
    resp = client.get(url)
    resp.raise_for_status()
    data = (resp.json() or [{}])[0] or {}
    auctions = data.get("auction") or []

    result.status = NOT_A_LISTING_SITE
    result.total_found = 0
    result.notes.append(f"{data.get('OFFICE') or office} has {len(auctions)} forthcoming MSTC e-auctions, named "
                        "after the selling government body (scrap / RVSF / hazardous waste lots)")
    result.notes.append("no bank property listings here; see check_mstcecommerce.py and check_ibapi.py")


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
