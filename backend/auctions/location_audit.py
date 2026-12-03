"""
Audit property map pins without trusting the accuracy engine's stored verdict.

Used by `manage.py audit_no_photo_coordinates` to flag photo-less rows whose
coordinates are missing, guessed, locality-contradicted, or disagree with a
curated Google building already in VERIFIED_STREETVIEW_GIS.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .accuracy_engine import (
    auto_matched_building_entry,
    find_verified_building_gis_entry,
    is_fallback_coordinate,
    is_within_ahmedabad_auda,
    portal_pin_agrees_with_listing_text,
    _haversine_meters,
)

# Stored / resolved pin farther than this from a name-matched curated building → FAIL.
REGISTRY_MISMATCH_FAIL_M = 500.0
# Mild disagreement (portal slightly off) → WARN.
REGISTRY_MISMATCH_WARN_M = 150.0
# DB row vs resolve_property_lat_lng disagreement.
RESOLVE_DISAGREE_WARN_M = 100.0

CRITICAL_FLAGS = frozenset({
    # Actively wrong GPS still stored on the row (not an honest null).
    "fallback_city_centre",
    "outside_auda",
    "locality_veto_failed",
    "registry_building_mismatch",
})
WARN_FLAGS = frozenset({
    "missing_coords",  # intentional null after clear_bogus_pin, or never had a pin
    "approximate_source",
    "registry_building_near_miss",
    "resolve_overrides_row",
    "can_recover_building_photo",
    "missing_sourced_location",
    "null_lat_stored_as_city",
})


def _safe_float(val: Any) -> Optional[float]:
    try:
        if val is None or val == "":
            return None
        return float(val)
    except (TypeError, ValueError):
        return None


def _listing_blob(prop) -> str:
    return f"{getattr(prop, 'title', '') or ''} {getattr(prop, 'description', '') or ''}"


def _sourced_location(prop) -> Dict[str, Any]:
    dd = getattr(prop, "ai_due_diligence", None) or {}
    di = dd.get("deepIntelligence") or {}
    sourced = di.get("sourcedLocation") or {}
    return sourced if isinstance(sourced, dict) else {}


def _location_source(prop) -> str:
    dd = getattr(prop, "ai_due_diligence", None) or {}
    di = dd.get("deepIntelligence") or {}
    return str(di.get("locationSource") or "").upper()


def property_has_no_photos(prop) -> bool:
    photos = getattr(prop, "photos", None)
    if isinstance(photos, list) and any(isinstance(p, str) and p.strip() for p in photos):
        return False
    image_url = (getattr(prop, "image_url", None) or "").strip()
    if image_url:
        return False
    match = str(getattr(prop, "image_match_type", "") or "")
    if match in ("NO_PHOTO_VERIFIED_RECORD", "PENDING_SEARCH", ""):
        return True
    return not photos


def audit_property_coordinates(prop) -> Dict[str, Any]:
    """
    Returns a structured audit row for one property.

    verdict: OK | WARN | FAIL
    flags: machine-readable reasons (see CRITICAL_FLAGS / WARN_FLAGS)
    """
    from .serializers import resolve_property_lat_lng

    auction_id = str(getattr(prop, "auction_id", "") or "")
    title = getattr(prop, "title", "") or ""
    description = getattr(prop, "description", "") or ""
    blob = _listing_blob(prop)
    sourced = _sourced_location(prop)
    loc_src = _location_source(prop)

    row_lat = _safe_float(getattr(prop, "latitude", None))
    row_lng = _safe_float(getattr(prop, "longitude", None))
    sourced_lat = _safe_float(sourced.get("lat"))
    sourced_lng = _safe_float(sourced.get("lng"))

    try:
        resolved_lat, resolved_lng = resolve_property_lat_lng(prop)
    except Exception:
        resolved_lat = resolved_lng = None

    flags: List[str] = []
    notes: List[str] = []

    if row_lat is None or row_lng is None:
        flags.append("missing_coords")
        notes.append("latitude/longitude null on the row")
    else:
        if is_fallback_coordinate(row_lat, row_lng):
            flags.append("fallback_city_centre")
            notes.append(f"row pin is city-centre fallback ({row_lat},{row_lng})")
        if not is_within_ahmedabad_auda(row_lat, row_lng):
            flags.append("outside_auda")
            notes.append("row pin outside Ahmedabad/AUDA box (or is fallback)")
        if not portal_pin_agrees_with_listing_text(row_lat, row_lng, blob):
            flags.append("locality_veto_failed")
            notes.append("row pin fails portal_pin_agrees_with_listing_text")

    if loc_src in ("", "APPROXIMATE"):
        flags.append("approximate_source")
        notes.append(f"locationSource={loc_src or 'MISSING'}")

    if loc_src == "PORTAL_PIN" and (sourced_lat is None or sourced_lng is None):
        flags.append("missing_sourced_location")
        notes.append("locationSource=PORTAL_PIN but sourcedLocation lat/lng missing")

    # Only the same bar as photo recovery: auto_matched_building_entry (auction id or
    # strict name/alias + 50 m camera). Plain find_verified can latch onto a different
    # society with a similar token — that must not create a false FAIL here.
    auto = auto_matched_building_entry(auction_id, title, description) or {}
    building = auto or {}
    b_lat = _safe_float(building.get("bldgLat") or building.get("lat"))
    b_lng = _safe_float(building.get("bldgLng") or building.get("lng"))
    building_place = building.get("matchedPlace") or building.get("label") or ""
    dist_to_building_m: Optional[float] = None

    pin_lat = row_lat if row_lat is not None else resolved_lat
    pin_lng = row_lng if row_lng is not None else resolved_lng
    if b_lat is not None and b_lng is not None and pin_lat is not None and pin_lng is not None:
        dist_to_building_m = round(_haversine_meters(pin_lat, pin_lng, b_lat, b_lng), 1)
        if dist_to_building_m > REGISTRY_MISMATCH_FAIL_M:
            flags.append("registry_building_mismatch")
            notes.append(
                f"pin {dist_to_building_m:.0f}m from auto-matched building "
                f"{building_place!r} @ {b_lat},{b_lng} (>{REGISTRY_MISMATCH_FAIL_M:.0f}m)"
            )
        elif dist_to_building_m > REGISTRY_MISMATCH_WARN_M:
            flags.append("registry_building_near_miss")
            notes.append(
                f"pin {dist_to_building_m:.0f}m from auto-matched building "
                f"{building_place!r} (>{REGISTRY_MISMATCH_WARN_M:.0f}m)"
            )
    elif not building:
        # Informational only: name index hit without passing auto_match (not a FAIL).
        weak = find_verified_building_gis_entry(title, description, title) or {}
        if weak.get("matchedPlace") or weak.get("label"):
            notes.append(
                f"name index suggests {weak.get('matchedPlace') or weak.get('label')!r} "
                "but auto_matched_building_entry did not accept it"
            )

    # Accuracy engine should have attached Street View thumbnails for auto-matched buildings.
    if auto and auto.get("panoId") and property_has_no_photos(prop):
        flags.append("can_recover_building_photo")
        notes.append(
            f"auto_matched_building_entry finds {auto.get('matchedPlace')!r} with panoId "
            "but property still has no photos — refresh_photo_accuracy should fix"
        )

    if (
        row_lat is not None and row_lng is not None
        and resolved_lat is not None and resolved_lng is not None
    ):
        d_resolve = _haversine_meters(row_lat, row_lng, float(resolved_lat), float(resolved_lng))
        if d_resolve > RESOLVE_DISAGREE_WARN_M:
            flags.append("resolve_overrides_row")
            notes.append(
                f"resolve_property_lat_lng ({resolved_lat},{resolved_lng}) is "
                f"{d_resolve:.0f}m from stored row pin"
            )
    elif row_lat is None and resolved_lat is not None:
        # Should not happen after city-centre fallback removal — flag if it returns.
        flags.append("resolve_overrides_row")
        notes.append(f"row has no pin but resolve returned {resolved_lat},{resolved_lng}")

    # Deduplicate while preserving order
    seen = set()
    uniq_flags = []
    for f in flags:
        if f not in seen:
            seen.add(f)
            uniq_flags.append(f)

    if any(f in CRITICAL_FLAGS for f in uniq_flags):
        verdict = "FAIL"
    elif any(f in WARN_FLAGS for f in uniq_flags):
        verdict = "WARN"
    else:
        verdict = "OK"

    return {
        "auction_id": auction_id,
        "property_id": str(getattr(prop, "property_id", "") or ""),
        "source": str(getattr(prop, "source", "") or ""),
        "title": (title or "")[:120],
        "image_match_type": str(getattr(prop, "image_match_type", "") or ""),
        "location_source": loc_src or "MISSING",
        "row_lat": row_lat,
        "row_lng": row_lng,
        "sourced_lat": sourced_lat,
        "sourced_lng": sourced_lng,
        "sourced_portal": sourced.get("source") or "",
        "resolved_lat": resolved_lat,
        "resolved_lng": resolved_lng,
        "building_place": building_place or "",
        "building_lat": b_lat,
        "building_lng": b_lng,
        "dist_to_building_m": dist_to_building_m,
        "auto_matched": bool(auto),
        "verdict": verdict,
        "flags": uniq_flags,
        "notes": notes,
        "detail_url": str(getattr(prop, "detail_url", "") or ""),
    }


def audit_no_photo_coordinates(queryset) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    Audit every property in `queryset` that has no photos.
    Returns (rows sorted FAIL→WARN→OK, summary counts).
    """
    rows: List[Dict[str, Any]] = []
    for prop in queryset.iterator(chunk_size=100):
        if not property_has_no_photos(prop):
            continue
        rows.append(audit_property_coordinates(prop))

    order = {"FAIL": 0, "WARN": 1, "OK": 2}
    rows.sort(key=lambda r: (order.get(r["verdict"], 9), -(r.get("dist_to_building_m") or 0), r["auction_id"]))

    summary = {
        "checked": len(rows),
        "fail": sum(1 for r in rows if r["verdict"] == "FAIL"),
        "warn": sum(1 for r in rows if r["verdict"] == "WARN"),
        "ok": sum(1 for r in rows if r["verdict"] == "OK"),
    }
    flag_counts: Dict[str, int] = {}
    for r in rows:
        for f in r["flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1
    summary["flags"] = flag_counts
    return rows, summary
