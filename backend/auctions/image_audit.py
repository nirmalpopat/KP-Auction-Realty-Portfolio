"""
Audit property photos without trusting stored image_match_type / has_verified_photo.

Used by `manage.py audit_property_images`. Re-runs provenance + recovery, then flags
rows where the DB claim disagrees with a fresh evaluate_photo_provenance_and_accuracy.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from .accuracy_engine import (
    FORBIDDEN_PHOTO_TOKENS,
    auto_matched_building_entry,
    evaluate_photo_provenance_and_accuracy,
    linked_portal_ids,
)
from .location_audit import property_has_no_photos

VERIFIED_MATCH_TYPES = frozenset({
    "BANK_SURVEYOR_PHOTO",
    "VERIFIED_SCHEME_PHOTO",
})
PHOTO_MATCH_TYPES = frozenset({
    "BANK_SURVEYOR_PHOTO",
    "VERIFIED_SCHEME_PHOTO",
    "GOOGLE_BUILDING_PHOTO",
})
EMPTY_MATCH_TYPES = frozenset({
    "NO_PHOTO_VERIFIED_RECORD",
    "PENDING_SEARCH",
    "",
})

CRITICAL_FLAGS = frozenset({
    "stored_photos_all_vetoed",
    "claimed_verified_but_fresh_rejects",
    "claimed_verified_but_google_only",
    "forbidden_url_still_stored",
    "match_type_claims_photo_but_empty",
    "has_verified_flag_but_not_verified",
})
WARN_FLAGS = frozenset({
    "can_recover_building_photo",
    "fresh_would_attach_photos",
    "match_type_stale",
    "score_stale",
    "image_url_without_photos",
    "photos_without_image_url",
    "google_building_shown_as_verified_score",
    "partial_photo_veto",
})


def _scheme_name(prop) -> str:
    dd = getattr(prop, "ai_due_diligence", None) or {}
    acc = dd.get("imageAccuracy") or {}
    prov = dd.get("imageProvenance") or {}
    di = dd.get("deepIntelligence") or {}
    return str(acc.get("schemeName") or prov.get("schemeName") or di.get("projectName") or "")


def _raw_photos(prop) -> List[str]:
    photos = getattr(prop, "photos", None)
    if not isinstance(photos, list):
        return []
    out = []
    for p in photos:
        if isinstance(p, str) and p.strip():
            out.append(p.strip())
    return out


def _fresh_eval(prop) -> Dict[str, Any]:
    dd = getattr(prop, "ai_due_diligence", None) or {}
    di = dd.get("deepIntelligence") or {}
    prov = dd.get("imageProvenance") or {}
    return evaluate_photo_provenance_and_accuracy(
        raw_photos=_raw_photos(prop),
        auction_id=str(getattr(prop, "auction_id", "") or ""),
        title=str(getattr(prop, "title", "") or ""),
        description=str(getattr(prop, "description", "") or ""),
        bank_property_code=str(getattr(prop, "bank_property_code", "") or ""),
        scheme_name=_scheme_name(prop),
        asset_category=str(getattr(prop, "asset_category", "") or ""),
        latitude=float(getattr(prop, "latitude", None)) if getattr(prop, "latitude", None) is not None else None,
        longitude=float(getattr(prop, "longitude", None)) if getattr(prop, "longitude", None) is not None else None,
        cdn_live_verified=bool(prov.get("cdnLinkVerifiedLive", True)),
        linked_ids=tuple(linked_portal_ids(di)),
    )


def audit_property_images(prop) -> Dict[str, Any]:
    """
    Returns a structured image-audit row.

    verdict: OK | WARN | FAIL
    """
    auction_id = str(getattr(prop, "auction_id", "") or "")
    title = str(getattr(prop, "title", "") or "")
    description = str(getattr(prop, "description", "") or "")
    stored_photos = _raw_photos(prop)
    stored_match = str(getattr(prop, "image_match_type", "") or "")
    stored_score = int(getattr(prop, "image_accuracy_score", 0) or 0)
    stored_verified = bool(getattr(prop, "has_verified_photo", False))
    image_url = (getattr(prop, "image_url", None) or "").strip()

    fresh = _fresh_eval(prop)
    fresh_photos = list(fresh.get("cleanPhotos") or [])
    fresh_match = str(fresh.get("matchType") or "")
    fresh_score = int(fresh.get("accuracyScore") or 0)
    fresh_verified = bool(fresh.get("hasVerifiedPhoto"))
    rejected = list(fresh.get("rejectedPhotosAudit") or [])

    flags: List[str] = []
    notes: List[str] = []

    # Forbidden / document URLs still sitting on the row (even if eval strips them).
    forbidden_hits = [
        u for u in stored_photos
        if any(tok in u.lower() for tok in FORBIDDEN_PHOTO_TOKENS)
        or u.lower().endswith(".mp4")
        or u.lower().endswith(".pdf")
    ]
    if forbidden_hits:
        flags.append("forbidden_url_still_stored")
        notes.append(f"{len(forbidden_hits)} forbidden/notice/doc URL(s) still in photos[]")

    if stored_photos and not fresh_photos:
        flags.append("stored_photos_all_vetoed")
        reasons = sorted({(r.get("reason") or "?") for r in rejected})
        notes.append(f"all {len(stored_photos)} stored photo(s) vetoed: {', '.join(reasons[:4])}")

    if stored_photos and fresh_photos and len(fresh_photos) < len(stored_photos):
        flags.append("partial_photo_veto")
        notes.append(f"fresh kept {len(fresh_photos)}/{len(stored_photos)} stored URL(s)")

    if stored_match in VERIFIED_MATCH_TYPES and not fresh_verified:
        flags.append("claimed_verified_but_fresh_rejects")
        notes.append(f"stored {stored_match} but fresh hasVerifiedPhoto=False ({fresh_match})")

    if stored_verified and not fresh_verified:
        flags.append("has_verified_flag_but_not_verified")
        notes.append("has_verified_photo=True but fresh evaluation says not verified")

    if stored_match in VERIFIED_MATCH_TYPES and fresh_match == "GOOGLE_BUILDING_PHOTO":
        flags.append("claimed_verified_but_google_only")
        notes.append("stored as verified scheme/surveyor but fresh is Google building photo only")

    if stored_match in PHOTO_MATCH_TYPES and not stored_photos and not image_url:
        flags.append("match_type_claims_photo_but_empty")
        notes.append(f"image_match_type={stored_match} but photos[] and image_url empty")

    if image_url and not stored_photos:
        flags.append("image_url_without_photos")
        notes.append("image_url set but photos[] empty")

    if stored_photos and not image_url:
        flags.append("photos_without_image_url")
        notes.append("photos[] present but image_url empty")

    if stored_match != fresh_match:
        flags.append("match_type_stale")
        notes.append(f"stored match {stored_match or '-'} != fresh {fresh_match or '-'}")

    if abs(stored_score - fresh_score) >= 5:
        flags.append("score_stale")
        notes.append(f"stored score {stored_score} vs fresh {fresh_score}")

    if fresh_match == "GOOGLE_BUILDING_PHOTO" and stored_verified:
        flags.append("google_building_shown_as_verified_score")
        notes.append("Google auto-match must not count as verified")

    auto = auto_matched_building_entry(auction_id, title, description) or {}
    if auto.get("panoId") and property_has_no_photos(prop):
        flags.append("can_recover_building_photo")
        notes.append(
            f"auto_matched {auto.get('matchedPlace')!r} has panoId but property has no photos"
        )

    if (not stored_photos) and fresh_photos:
        flags.append("fresh_would_attach_photos")
        notes.append(f"fresh eval would attach {len(fresh_photos)} photo(s) via recovery")

    seen = set()
    uniq_flags: List[str] = []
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
        "title": title[:120],
        "stored_match_type": stored_match,
        "fresh_match_type": fresh_match,
        "stored_score": stored_score,
        "fresh_score": fresh_score,
        "stored_verified": stored_verified,
        "fresh_verified": fresh_verified,
        "stored_photo_count": len(stored_photos),
        "fresh_photo_count": len(fresh_photos),
        "rejected_count": len(rejected),
        "rejected_reasons": sorted({(r.get("reason") or "?") for r in rejected}),
        "auto_matched": bool(auto),
        "auto_matched_place": auto.get("matchedPlace") or "",
        "verdict": verdict,
        "flags": uniq_flags,
        "notes": notes,
        "detail_url": str(getattr(prop, "detail_url", "") or ""),
        "sample_stored_photo": (stored_photos[0][:160] if stored_photos else ""),
        "sample_fresh_photo": (fresh_photos[0][:160] if fresh_photos else ""),
    }


def audit_all_property_images(queryset) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for prop in queryset.iterator(chunk_size=50):
        rows.append(audit_property_images(prop))

    order = {"FAIL": 0, "WARN": 1, "OK": 2}
    rows.sort(key=lambda r: (order.get(r["verdict"], 9), r["auction_id"]))

    summary: Dict[str, Any] = {
        "checked": len(rows),
        "fail": sum(1 for r in rows if r["verdict"] == "FAIL"),
        "warn": sum(1 for r in rows if r["verdict"] == "WARN"),
        "ok": sum(1 for r in rows if r["verdict"] == "OK"),
        "with_stored_photos": sum(1 for r in rows if r["stored_photo_count"] > 0),
        "without_stored_photos": sum(1 for r in rows if r["stored_photo_count"] == 0),
    }
    flag_counts: Dict[str, int] = {}
    for r in rows:
        for f in r["flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1
    summary["flags"] = flag_counts
    return rows, summary
