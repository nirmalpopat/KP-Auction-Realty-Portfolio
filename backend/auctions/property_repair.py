"""
Apply safe DB repairs from coordinate + image audits.

Used by `manage.py repair_property_accuracy`. Never invents map pins from locality
tables — only (1) curated auto-matched building coords, (2) clearing known-bad
fallback / vetoed pins to null, (3) re-running photo provenance + Street View recovery.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List, Optional, Tuple

from .accuracy_engine import auto_matched_building_entry, is_fallback_coordinate
from .image_audit import audit_property_images
from .location_audit import (
    REGISTRY_MISMATCH_WARN_M,
    audit_property_coordinates,
    _safe_float,
)

PHOTO_REFRESH_FLAGS = frozenset({
    "stored_photos_all_vetoed",
    "claimed_verified_but_fresh_rejects",
    "claimed_verified_but_google_only",
    "forbidden_url_still_stored",
    "match_type_claims_photo_but_empty",
    "has_verified_flag_but_not_verified",
    "can_recover_building_photo",
    "fresh_would_attach_photos",
    "match_type_stale",
    "score_stale",
    "image_url_without_photos",
    "photos_without_image_url",
    "google_building_shown_as_verified_score",
    "partial_photo_veto",
})

PIN_REPLACE_FLAGS = frozenset({
    "missing_coords",
    "fallback_city_centre",
    "outside_auda",
    "locality_veto_failed",
    "registry_building_mismatch",
    "registry_building_near_miss",
    "resolve_overrides_row",
})

PIN_CLEAR_FLAGS = frozenset({
    "fallback_city_centre",
    "outside_auda",
    "locality_veto_failed",
})


def _deep_intelligence(prop) -> Dict[str, Any]:
    dd = getattr(prop, "ai_due_diligence", None) or {}
    if not isinstance(dd, dict):
        dd = {}
    di = dd.get("deepIntelligence") or {}
    return dd, (di if isinstance(di, dict) else {})


def plan_property_repair(
    prop,
    *,
    coords: bool = True,
    photos: bool = True,
) -> Dict[str, Any]:
    """Decide repair actions for one property (no writes)."""
    coord = audit_property_coordinates(prop)
    image = audit_property_images(prop)
    auction_id = str(getattr(prop, "auction_id", "") or "")
    title = getattr(prop, "title", "") or ""
    description = getattr(prop, "description", "") or ""
    auto = auto_matched_building_entry(auction_id, title, description) or {}
    b_lat = _safe_float(auto.get("bldgLat") or auto.get("lat"))
    b_lng = _safe_float(auto.get("bldgLng") or auto.get("lng"))

    actions: List[str] = []
    reasons: List[str] = []

    coord_flags = set(coord.get("flags") or [])
    image_flags = set(image.get("flags") or [])
    dist = coord.get("dist_to_building_m")

    if coords:
        needs_pin_from_building = bool(auto) and b_lat is not None and b_lng is not None and (
            bool(coord_flags & PIN_REPLACE_FLAGS)
            or (dist is not None and dist > REGISTRY_MISMATCH_WARN_M)
            or coord.get("row_lat") is None
            or coord.get("row_lng") is None
        )
        if needs_pin_from_building:
            actions.append("apply_building_pin")
            reasons.append(
                f"set pin to auto-matched {auto.get('matchedPlace')!r} @ {b_lat},{b_lng}"
                + (f" (was {dist:.0f}m away)" if dist is not None else "")
            )
        elif coord_flags & PIN_CLEAR_FLAGS and not auto:
            # Honest empty pin — do not leave city-centre / locality-contradicted GPS.
            row_lat, row_lng = coord.get("row_lat"), coord.get("row_lng")
            if row_lat is not None and (
                is_fallback_coordinate(row_lat, row_lng)
                or "outside_auda" in coord_flags
                or "locality_veto_failed" in coord_flags
            ):
                actions.append("clear_bogus_pin")
                reasons.append(
                    f"clear untrusted pin {row_lat},{row_lng} "
                    f"(flags={','.join(sorted(coord_flags & PIN_CLEAR_FLAGS))}; no building match)"
                )

    if photos and (image_flags & PHOTO_REFRESH_FLAGS):
        actions.append("refresh_photos")
        reasons.append(
            f"re-evaluate photos ({','.join(sorted(image_flags & PHOTO_REFRESH_FLAGS))})"
        )

    return {
        "auction_id": auction_id,
        "property_id": str(getattr(prop, "property_id", "") or ""),
        "title": (title or "")[:120],
        "actions": actions,
        "reasons": reasons,
        "coord_verdict": coord.get("verdict"),
        "image_verdict": image.get("verdict"),
        "coord_flags": list(coord.get("flags") or []),
        "image_flags": list(image.get("flags") or []),
        "building_place": auto.get("matchedPlace") or "",
        "building_lat": b_lat,
        "building_lng": b_lng,
        "will_change": bool(actions),
    }


def apply_property_repair(
    prop,
    *,
    dry_run: bool = False,
    coords: bool = True,
    photos: bool = True,
) -> Dict[str, Any]:
    """
    Apply planned repairs. Returns the plan plus `applied` / `before` / `after` snapshots.
    """
    plan = plan_property_repair(prop, coords=coords, photos=photos)
    before = {
        "latitude": getattr(prop, "latitude", None),
        "longitude": getattr(prop, "longitude", None),
        "image_match_type": getattr(prop, "image_match_type", None),
        "image_accuracy_score": getattr(prop, "image_accuracy_score", None),
        "photo_count": len(prop.photos) if isinstance(getattr(prop, "photos", None), list) else 0,
        "has_verified_photo": bool(getattr(prop, "has_verified_photo", False)),
    }
    applied: List[str] = []

    if not plan["actions"]:
        return {**plan, "applied": [], "before": before, "after": before, "saved": False}

    if dry_run:
        return {**plan, "applied": list(plan["actions"]), "before": before, "after": before, "saved": False}

    dd, di = _deep_intelligence(prop)
    di = deepcopy(di)
    dd = deepcopy(dd)

    if "apply_building_pin" in plan["actions"] and plan["building_lat"] is not None:
        prop.latitude = float(plan["building_lat"])
        prop.longitude = float(plan["building_lng"])
        di["sourcedLocation"] = {
            "lat": float(plan["building_lat"]),
            "lng": float(plan["building_lng"]),
            "source": "curated_building_registry",
            "listingId": plan["auction_id"],
            "matchedPlace": plan["building_place"],
        }
        di["locationSource"] = "AUTO_MATCHED_BUILDING"
        if plan["building_place"] and not di.get("projectName"):
            di["projectName"] = plan["building_place"]
        applied.append("apply_building_pin")

    elif "clear_bogus_pin" in plan["actions"]:
        prop.latitude = None
        prop.longitude = None
        sourced = di.get("sourcedLocation") if isinstance(di.get("sourcedLocation"), dict) else {}
        s_lat = _safe_float((sourced or {}).get("lat"))
        s_lng = _safe_float((sourced or {}).get("lng"))
        if s_lat is not None and (
            is_fallback_coordinate(s_lat, s_lng)
            or "locality_veto_failed" in plan["coord_flags"]
            or "outside_auda" in plan["coord_flags"]
            or "fallback_city_centre" in plan["coord_flags"]
        ):
            di.pop("sourcedLocation", None)
        di["locationSource"] = "APPROXIMATE"
        applied.append("clear_bogus_pin")

    if "refresh_photos" in plan["actions"] or applied:
        # Always refresh photos after pin changes so Street View recovery can run.
        if "refresh_photos" not in applied and "refresh_photos" in plan["actions"]:
            applied.append("refresh_photos")
        elif "refresh_photos" not in plan["actions"] and "apply_building_pin" in applied:
            # Pin fix often unlocks photo recovery — refresh anyway.
            applied.append("refresh_photos")

    dd["deepIntelligence"] = di
    prop.ai_due_diligence = dd
    # Property.save() re-runs update_readiness_flags (photo provenance + recovery).
    prop.save()
    if "refresh_photos" in plan["actions"] and "refresh_photos" not in applied:
        applied.append("refresh_photos")

    after = {
        "latitude": getattr(prop, "latitude", None),
        "longitude": getattr(prop, "longitude", None),
        "image_match_type": getattr(prop, "image_match_type", None),
        "image_accuracy_score": getattr(prop, "image_accuracy_score", None),
        "photo_count": len(prop.photos) if isinstance(getattr(prop, "photos", None), list) else 0,
        "has_verified_photo": bool(getattr(prop, "has_verified_photo", False)),
    }
    return {**plan, "applied": applied, "before": before, "after": after, "saved": True}


def repair_queryset(
    queryset,
    *,
    dry_run: bool = False,
    coords: bool = True,
    photos: bool = True,
    limit: int = 0,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    scanned = 0
    for prop in queryset.iterator(chunk_size=50):
        scanned += 1
        result = apply_property_repair(prop, dry_run=dry_run, coords=coords, photos=photos)
        if result.get("will_change"):
            results.append(result)
            if limit > 0 and len(results) >= limit:
                break

    summary = {
        "scanned": scanned,
        "changed": len(results),
        "apply_building_pin": sum(1 for r in results if "apply_building_pin" in r["actions"]),
        "clear_bogus_pin": sum(1 for r in results if "clear_bogus_pin" in r["actions"]),
        "refresh_photos": sum(1 for r in results if "refresh_photos" in r["actions"]),
        "dry_run": dry_run,
    }
    return results, summary
