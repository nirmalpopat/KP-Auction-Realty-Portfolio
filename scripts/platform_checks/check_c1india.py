"""
C1 India (c1india.com) availability check.

c1india.com is C1 India's company site (e-procurement software) and lists no properties itself. Its bank
auctions run on bankeauctions.com (see check_bankeauctions.py) and auctiononclick.com, which this checks.

    python scripts/platform_checks/check_c1india.py [--city ahmedabad] [--limit 5] [--json]
"""
import requests

from _common import NOT_A_LISTING_SITE, UNREACHABLE, PoliteClient, CheckResult, main

PLATFORM = "C1 India"
WEBSITE = "c1india.com"
MARKETPLACE = "https://auctiononclick.com/propertylisting"


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"GET https://www.c1india.com/e-auction-solution, GET {MARKETPLACE}"
    page = client.get("https://www.c1india.com/e-auction-solution").text
    portals = [p for p in ("bankeauctions.com", "auctiononclick.com") if p in page]
    result.notes.append(f"c1india.com links to its auction portals: {', '.join(portals) or 'none found'}")

    try:
        resp = client.get(MARKETPLACE)
    except requests.exceptions.SSLError:
        result.status = UNREACHABLE
        result.notes.append("auctiononclick.com fails TLS certificate verification (incomplete certificate chain); "
                            "not read. Bank auctions are covered by check_bankeauctions.py")
        return
    result.status = NOT_A_LISTING_SITE
    result.notes.append(f"auctiononclick.com responded HTTP {resp.status_code}; it is a C1 marketplace front-end, "
                        "use check_bankeauctions.py for the bank auction feed")


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
