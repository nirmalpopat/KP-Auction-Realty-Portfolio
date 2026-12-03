"""
BanksAuctions detail-page truth helpers.

Catalog cards often only have slug titles like "Sarfaesi In Gandhinagar".
The SSR / HTML detail page carries the real address, society, borrower, and map pin.
Use these helpers from the daily scraper and from
`manage.py rehydrate_banksauctions_details` so existing rows can be repaired the same way.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from auctions.accuracy_engine import (
    enrich_property_title,
    extract_project_scheme_name,
    is_shallow_listing_text,
    parse_portal_lat_lng,
    portal_pin_agrees_with_listing_text,
    resolve_title_city,
    synthesize_property_title,
)


def decode_next_rsc_blob(html: str) -> str:
    """Join Next.js flight chunks into a searchable string."""
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html or "", re.DOTALL)
    out = []
    for c in chunks:
        try:
            out.append(c.encode("utf-8").decode("unicode_escape"))
        except Exception:
            out.append(c)
    return "\n".join(out)


def parse_banksauctions_detail_html(html: str) -> Dict[str, Any]:
    """
    Extract address / society / borrower / map pin from a banksauctions property HTML page.
    Returns only fields that were found (missing keys mean not present on the page).
    """
    html = html or ""
    rsc = decode_next_rsc_blob(html)
    blob = f"{rsc}\n{html}"
    out: Dict[str, Any] = {}

    m_addr = re.search(r'"address"\s*:\s*"([^"]+)"', blob)
    if m_addr:
        out["address"] = m_addr.group(1).strip()

    m_soc = re.search(r'"society"\s*:\s*"([^"]+)"', blob, re.I)
    if m_soc:
        out["society"] = m_soc.group(1).strip()

    m_loc = re.search(r'"locality"\s*:\s*"([^"]+)"', blob, re.I)
    if m_loc:
        out["locality"] = m_loc.group(1).strip()

    m_city = re.search(r'"city"\s*:\s*"([^"]+)"', blob, re.I)
    if m_city:
        out["city"] = m_city.group(1).strip()

    m_bor = re.search(r'"borrower_name"\s*:\s*"([^"]+)"', blob, re.I)
    if m_bor:
        out["borrower"] = m_bor.group(1).strip()

    m_loan = re.search(
        r"(?:loan\s*(?:a/?c|account|acct)?\.?\s*(?:no\.?)?\s*[:\-]?\s*)([A-Z]{2,}\w*\d[\w\-]{6,})",
        blob,
        re.I,
    )
    if m_loan:
        out["loanCustomerId"] = m_loan.group(1).strip().upper()
    else:
        m_loan2 = re.search(r"\b(MHFL[A-Z0-9]{8,}|[A-Z]{3,}\d{8,})\b", blob)
        if m_loan2:
            out["loanCustomerId"] = m_loan2.group(1).strip().upper()

    pin = parse_portal_lat_lng(blob)
    if pin:
        out["latitude"], out["longitude"] = pin

    return out


def banksauctions_detail_url(prop) -> str:
    """Best detail URL for a Property row."""
    for cand in (getattr(prop, "detail_url", None), getattr(prop, "portal_url", None) if hasattr(prop, "portal_url") else None):
        u = (cand or "").strip()
        if "banksauctions.com/properties/" in u:
            return u
    aid = str(getattr(prop, "auction_id", "") or "").strip()
    if aid:
        return f"https://banksauctions.com/properties/{aid}"
    return ""


def banksauctions_detail_url_candidates(prop) -> List[str]:
    """Ordered URLs to try (stored detail URL first, then bare auction id)."""
    seen = set()
    out: List[str] = []
    primary = banksauctions_detail_url(prop)
    aid = str(getattr(prop, "auction_id", "") or "").strip()
    bare = f"https://banksauctions.com/properties/{aid}" if aid else ""
    for u in (primary, bare):
        u = (u or "").strip()
        if u and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def property_needs_banksauctions_rehydrate(prop) -> bool:
    """True when title/address is a catalog stub and/or portal map pin is missing."""
    dd = prop.ai_due_diligence or {}
    di = dd.get("deepIntelligence") or {}
    sourced = di.get("sourcedLocation") or {}
    missing_pin = not sourced.get("lat")
    shallow = is_shallow_listing_text(prop.title or "", prop.description or "")
    weak_project = not extract_project_scheme_name(prop.title or "", prop.description or "")
    return bool(missing_pin or shallow or weak_project)


def apply_banksauctions_detail_to_property(prop, detail: Dict[str, Any]) -> List[str]:
    """
    Mutates `prop` (not saved) with detail-page fields.
    Returns list of changed field names / logical keys.
    """
    changed: List[str] = []
    dd = dict(prop.ai_due_diligence or {})
    di = dict(dd.get("deepIntelligence") or {})

    address = (detail.get("address") or "").strip()
    society = (detail.get("society") or "").strip()
    locality = (detail.get("locality") or "").strip()
    city = (detail.get("city") or prop.city or "").strip()
    borrower = (detail.get("borrower") or "").strip()

    if address and (
        len(address) > len(prop.description or "")
        or is_shallow_listing_text(prop.title or "", prop.description or "")
    ):
        if address != (prop.description or "").strip():
            prop.description = address
            changed.append("description")

    desc_for_title = prop.description or address
    title_city = resolve_title_city(desc_for_title, city or "Gandhinagar", locality)
    new_title = enrich_property_title(prop.title or "", desc_for_title, title_city, locality or prop.sub_district or "")
    if not new_title or is_shallow_listing_text(new_title, ""):
        new_title = synthesize_property_title(
            prop.asset_category or "",
            "",
            desc_for_title,
            title_city,
            prop.title or "",
        )
    if new_title and new_title != (prop.title or "").strip():
        prop.title = new_title
        changed.append("title")

    project = society or extract_project_scheme_name(prop.title or "", prop.description or "")
    if project and project != (di.get("projectName") or ""):
        di["projectName"] = project
        changed.append("projectName")

    if city and city != (prop.city or ""):
        prop.city = city
        changed.append("city")

    if locality:
        sub = f"{locality}, {city}" if city else locality
        if sub != (prop.sub_district or ""):
            prop.sub_district = sub
            changed.append("sub_district")

    if borrower and (prop.borrower or "") in ("", "Not Disclosed", "Not Available", None):
        prop.borrower = borrower
        changed.append("borrower")

    loan = (detail.get("loanCustomerId") or "").strip().upper()
    if loan:
        from auctions.accuracy_engine import is_real_loan_customer_id
        if is_real_loan_customer_id(loan) and loan != (prop.loan_customer_id or "").strip().upper():
            # Prefer real bank loan over synthetic LN-*/CIF-FA-* placeholders.
            cur = (prop.loan_customer_id or "").strip().upper()
            if (not cur) or (not is_real_loan_customer_id(cur)):
                prop.loan_customer_id = loan
                changed.append("loan_customer_id")
                di["loanCustomerId"] = loan

    lat, lng = detail.get("latitude"), detail.get("longitude")
    listing_blob = f"{prop.title or ''} {prop.description or ''} {address} {society} {locality} {city}"
    if lat is not None and lng is not None and portal_pin_agrees_with_listing_text(lat, lng, listing_blob):
        prop.latitude = float(lat)
        prop.longitude = float(lng)
        di["sourcedLocation"] = {
            "lat": float(lat),
            "lng": float(lng),
            "source": "banksauctions.com",
            "listingId": str(prop.auction_id or ""),
        }
        di["locationSource"] = "PORTAL_PIN"
        changed.append("latitude")
        changed.append("longitude")
        changed.append("sourcedLocation")
    elif lat is not None and lng is not None:
        # Keep junk portal GPS out of sourcedLocation (district defaults, wrong suburb).
        rejected = list(di.get("rejectedPortalPins") or [])
        rejected.append(
            {
                "lat": float(lat),
                "lng": float(lng),
                "source": "banksauctions.com",
                "listingId": str(prop.auction_id or ""),
                "reason": "LOCALITY_MISMATCH",
            }
        )
        di["rejectedPortalPins"] = rejected[-10:]
        changed.append("rejectedPortalPins")

    if changed:
        # Drop stale approximate location labels so serializers recompute from address
        dd.pop("propertyLocation", None)
        di.pop("propertyLocation", None)
        dd["deepIntelligence"] = di
        prop.ai_due_diligence = dd
        if "ai_due_diligence" not in changed:
            changed.append("ai_due_diligence")

    return sorted(set(changed))
