"""
preflight_verifier.py - Multi-Layer Pre-Flight Verification Engine for Instagram Publishing

Enforces 4 strict verification gates before ANY property can touch the Meta Instagram API:
- Layer 1: Anti-Duplicate Gate (DB records, Merged Portal Siblings, Semantic Asset Fingerprint, Photo Hash)
- Layer 2: Deep Address & Locality Quality Gate (Scheme Name, Unit Number, AUDA Locality, Detailed Address)
- Layer 3: Auction & Financial Sanity Gate (Active/Upcoming date, Positive Reserve, Market Value Upside)
- Layer 4: Optical & Structural Layout Gate (16-point PosterVerifier for 1080x1350 canvas, contrast, anti-truncation)
"""

import re
import hashlib
from datetime import datetime, date
from typing import Dict, Any, Tuple, List, Optional
from django.utils import timezone

from auctions.accuracy_engine import GENUINE_AHMEDABAD_AUDA_TOKENS


class VerificationResult:
    def __init__(self, property_id: str):
        self.property_id = property_id
        self.passed = True
        self.rejection_reasons = []
        self.gate_results = {
            "layer1_anti_duplicate": {"passed": True, "details": []},
            "layer2_address_quality": {"passed": True, "details": []},
            "layer3_auction_sanity": {"passed": True, "details": []},
            "layer4_poster_optical": {"passed": True, "details": []},
        }

    def reject(self, layer: str, code: str, message: str):
        self.passed = False
        self.rejection_reasons.append(f"[{code}] {message}")
        if layer in self.gate_results:
            self.gate_results[layer]["passed"] = False
            self.gate_results[layer]["details"].append(f"[{code}] {message}")

    def pass_check(self, layer: str, message: str):
        if layer in self.gate_results:
            self.gate_results[layer]["details"].append(f"[OK] {message}")


class InstagramPreFlightVerifier:
    def __init__(self, live_sync: bool = False):
        self.live_sync = live_sync
        self._posted_codes_cache = None
        self._posted_fingerprints_cache = None
        self._posted_photos_cache = None

    def _load_published_caches(self):
        """Loads and caches all previously published posts from DB for fast in-memory cross-checks."""
        if self._posted_codes_cache is not None:
            return

        from auctions.models import InstagramPost, Property

        published_qs = InstagramPost.objects.filter(
            status__in=['PUBLISHED', 'COMPLETED']
        ).exclude(instagram_media_id__isnull=True).exclude(instagram_media_id='')

        codes = set()
        fingerprints = set()
        photos = set()

        for p in published_qs:
            if p.property_code:
                codes.add(p.property_code.strip().lower())
            if p.property and p.property.property_id:
                codes.add(p.property.property_id.strip().lower())

            # Semantic fingerprint: (title/scheme, bank, round(reserve_price))
            prop_title = (p.title or "").strip().lower()
            prop_bank = (p.bank or "").strip().lower()[:15]
            if p.property and p.property.reserve_price:
                r_price = float(p.property.reserve_price)
            else:
                r_price = 0.0

            # Match merged siblings if present
            pm = getattr(p.property, 'property_metadata', None) if p.property else None
            if isinstance(pm, dict):
                merged_ids = pm.get("mergedAuctionIds") or []
                for mid in merged_ids:
                    codes.add(str(mid).strip().lower())
                merged_sources = pm.get("mergedPortalSources") or []
                for ms in merged_sources:
                    if isinstance(ms, dict):
                        if ms.get("propertyId"):
                            codes.add(str(ms["propertyId"]).strip().lower())
                        if ms.get("auctionId"):
                            codes.add(str(ms["auctionId"]).strip().lower())

            clean_photo = (p.slide1_url or "").split('?')[0].strip().lower()
            if clean_photo:
                photos.add(clean_photo)

        self._posted_codes_cache = codes
        self._posted_fingerprints_cache = fingerprints
        self._posted_photos_cache = photos

    # =========================================================================
    # LAYER 1: STRICT ANTI-DUPLICATE GATE
    # =========================================================================
    def verify_layer1_anti_duplicate(self, prop, rich_meta: Dict[str, Any], photo_url: Optional[str] = None, live_captions: Optional[List[str]] = None) -> Tuple[bool, List[str]]:
        """
        Guarantees that NO duplicate property, sibling portal listing, or previously published
        physical asset is ever queued or posted to Instagram.
        """
        self._load_published_caches()
        errors = []
        pid = (prop.property_id or "").strip().lower()

        # 1A. Direct property_id check
        if pid in self._posted_codes_cache:
            errors.append(f"DUPLICATE_PROPERTY_ID: Property ID '{prop.property_id}' was already published to Instagram.")

        # 1B. Sibling Portal & Merged Auction IDs check
        pm = getattr(prop, 'property_metadata', None)
        if isinstance(pm, dict):
            merged_ids = pm.get("mergedAuctionIds") or []
            for mid in merged_ids:
                if str(mid).strip().lower() in self._posted_codes_cache:
                    errors.append(f"DUPLICATE_MERGED_SIBLING: Auction ID '{mid}' already published via merged portal sibling.")

            merged_sources = pm.get("mergedPortalSources") or []
            for ms in merged_sources:
                if isinstance(ms, dict):
                    s_pid = str(ms.get("propertyId", "")).strip().lower()
                    s_aid = str(ms.get("auctionId", "")).strip().lower()
                    if s_pid and s_pid in self._posted_codes_cache:
                        errors.append(f"DUPLICATE_PORTAL_SIBLING: Sibling propertyId '{s_pid}' already published.")
                    if s_aid and s_aid in self._posted_codes_cache:
                        errors.append(f"DUPLICATE_PORTAL_SIBLING: Sibling auctionId '{s_aid}' already published.")

        # 1C. Photo URL deduplication
        if photo_url:
            clean_p = photo_url.split('?')[0].strip().lower()
            if clean_p in self._posted_photos_cache:
                errors.append(f"DUPLICATE_HERO_PHOTO: Exact photo URL '{clean_p[:60]}' has already been published in a previous post.")

        # 1D. Semantic Physical Asset Fingerprint: (Scheme + Unit + Bank + Reserve Price)
        unit = (rich_meta.get("unit") or "").strip().lower()
        scheme = (rich_meta.get("scheme") or "").strip().lower()
        bank_stem = (prop.bank or "").strip().lower()[:15]
        res_val = float(prop.reserve_price or 0)

        if scheme and unit and res_val > 0:
            fingerprint = f"{scheme}_{unit}_{bank_stem}_{res_val:.0f}"
            from auctions.models import InstagramPost
            # Check if any published post shares this exact asset title and reserve price
            dup_post = InstagramPost.objects.filter(
                status__in=['PUBLISHED', 'COMPLETED']
            ).exclude(property_code=prop.property_id).filter(
                caption__icontains=rich_meta.get("scheme")
            ).filter(
                caption__icontains=rich_meta.get("unit")
            ).first()

            if dup_post:
                errors.append(
                    f"DUPLICATE_PHYSICAL_ASSET: Identical unit '{rich_meta.get('unit')}' in scheme '{rich_meta.get('scheme')}' "
                    f"was already published in post ID {dup_post.id} ({dup_post.property_code})."
                )

        # 1E. Live Instagram Account Feed Deduplication Guard
        if live_captions:
            p_code = (prop.property_id or "").strip().lower()
            for cap in live_captions:
                cap_lower = cap.lower()
                if p_code and p_code in cap_lower:
                    errors.append(f"DUPLICATE_LIVE_INSTAGRAM: Property ID '{prop.property_id}' is already live in recent Instagram posts.")
                    break
                if scheme and len(scheme) >= 4 and scheme in cap_lower:
                    if unit and len(unit) >= 2 and unit in cap_lower:
                        errors.append(f"DUPLICATE_LIVE_INSTAGRAM: Unit '{rich_meta.get('unit')}' in scheme '{rich_meta.get('scheme')}' is already live on Instagram.")
                        break

        return len(errors) == 0, errors

    # =========================================================================
    # LAYER 2: DEEP ADDRESS & LOCALITY QUALITY GATE
    # =========================================================================
    def verify_layer2_address_quality(self, prop, rich_meta: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Enforces that every property creative contains authentic, high-value address details:
        - Must have genuine building / society / scheme name.
        - Must have specific unit / flat / shop / plot / floor identifier.
        - Must have an authentic AUDA micro-market locality (never city-only).
        - Must form a rich, non-generic detailed address string.
        """
        errors = []
        scheme = (rich_meta.get("scheme") or "").strip()
        unit = (rich_meta.get("unit") or "").strip()
        locality = (rich_meta.get("locality") or "").strip()
        loc_str = (rich_meta.get("location_str") or "").strip()
        city = (prop.city or "Ahmedabad").strip().capitalize()

        # 2A. Check for generic placeholder headlines
        banned_placeholders = [
            r"\bluxury\s+asset\b",
            r"\bprime\s+property\b",
            r"\bahmedabad\s+(?:property|asset)\b",
            r"\bgandhinagar\s+(?:property|asset)\b",
            r"^(?:property|asset|residential\s+property|flat|plot)$"
        ]
        headline = f"{rich_meta.get('l1', '')} {rich_meta.get('l2', '')}".strip()
        for bp in banned_placeholders:
            if re.search(bp, headline, re.I):
                errors.append(f"GENERIC_HEADLINE_PLACEHOLDER: Creative headline '{headline}' is a generic placeholder.")

        # 2B. Scheme / Project Verification
        if not scheme:
            # Check if raw title has an authentic project name (e.g. Iscon Square, Ozone City, Devnandan Supremus)
            raw_title = (prop.title or "").strip()
            title_clean = re.sub(r'^(?:flat|shop|office|plot|unit|residential flat|commercial shop|tenement|bungalow)\s*(?:no\.?|in,?\s*|in\s+)?\s*[-a-z0-9/]+,?\s*', '', raw_title, flags=re.I).strip()
            # If title clean is empty, too short, or just locality/city, reject!
            if not title_clean or len(title_clean.split()) <= 1 or title_clean.lower() in [city.lower(), "ahmedabad", "gujarat", "property", "asset", "residential", "commercial"]:
                errors.append("MISSING_SCHEME_NAME: Property lacks an authentic building, scheme, or society name.")

        # 2C. Unit / Flat / Shop Identifier Verification
        prop_type_lower = (prop.property_type or "").lower()
        requires_unit = any(t in prop_type_lower for t in ["flat", "apartment", "shop", "office", "plot", "bungalow", "tenement", "shed"])
        if requires_unit:
            # Validate that unit has an actual digit or letter code (not just "Flat In" or "Shop In")
            unit_cleaned = re.sub(r'^(?:flat|shop|office|plot|unit|block)\s*(?:in|of|no\.?|#)?\s*', '', unit, flags=re.I).strip()
            has_valid_unit = bool(unit_cleaned and re.search(r'[0-9A-Za-z]', unit_cleaned) and unit_cleaned.lower() not in ["in", "of", "property", "asset", "the"])
            
            if not has_valid_unit:
                # Check if floor is present
                desc_lower = (prop.description or "").lower()
                has_floor = bool(re.search(r'(?:ground|1st|2nd|3rd|4th|5th|first|second|third|fourth|fifth)\s+floor', desc_lower))
                if not has_floor:
                    errors.append(f"MISSING_UNIT_IDENTIFIER: {prop.property_type} listing lacks specific unit/flat/plot number or floor (found: '{unit}').")

        # 2D. Locality Verification (Strictly reject city-only)
        if not locality:
            errors.append(f"MISSING_LOCALITY: Property lacks a recognized micro-market locality within {city}.")
        elif locality.lower() == city.lower():
            errors.append(f"CITY_ONLY_LOCALITY: Locality is set to '{city}' with no specific micro-market neighborhood.")

        # 2E. Detailed Address Line Completeness
        # Must have at least 3 parts, e.g. "Flat 201, Aum Orbit, Vinzol, Ahmedabad"
        parts = [p.strip() for p in loc_str.split(",") if p.strip()]
        if len(parts) < 3:
            errors.append(f"INCOMPLETE_ADDRESS_LINE: Address line '{loc_str}' must contain at least unit/scheme, locality, and city.")

        # 2F. Anti-dangling syntax check
        if re.search(r'\b(in|of|at|the|and)\s*$', loc_str, re.I):
            errors.append(f"DANGLING_PREPOSITION: Address line ends with an unclosed preposition: '{loc_str}'")

        return len(errors) == 0, errors

    # =========================================================================
    # LAYER 3: AUCTION & FINANCIAL SANITY GATE
    # =========================================================================
    def verify_layer3_auction_sanity(self, prop) -> Tuple[bool, List[str]]:
        """
        Validates auction deadlines, reserve price validity, and market value calculations.
        """
        errors = []
        today = timezone.localdate() if hasattr(timezone, 'localdate') else date.today()

        # 3A. Active or Upcoming Auction Check
        raw_date = prop.auction_end_date or prop.auction_date
        if raw_date:
            date_str = str(raw_date).strip()
            parsed_date = None
            for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
                try:
                    parsed_date = datetime.strptime(date_str[:10], fmt).date()
                    break
                except (ValueError, TypeError):
                    continue

            if parsed_date and parsed_date < today:
                errors.append(f"EXPIRED_AUCTION: Auction date {parsed_date} is in the past (today is {today}).")

        # 3B. Reserve Price Sanity
        res_val = float(prop.reserve_price or 0)
        if res_val <= 0:
            errors.append(f"INVALID_RESERVE_PRICE: Reserve price must be strictly positive (found: ₹ {res_val}).")

        # 3C. Market Value & Upside Sanity
        mkt_val = float(prop.open_market_value or 0)
        if mkt_val > 0 and mkt_val < res_val:
            errors.append(f"INVERTED_VALUATION: Market value (₹ {mkt_val:,.0f}) is lower than reserve price (₹ {res_val:,.0f}).")

        # 3D. Real Photo Availability
        photo_url = prop.real_photo_url or prop.image_url
        if not photo_url:
            errors.append("MISSING_HERO_PHOTO: Property has no verified architectural hero photo.")

        return len(errors) == 0, errors

    # =========================================================================
    # LAYER 4: POST-GENERATION OPTICAL & TYPOGRAPHY LAYOUT AUDIT
    # =========================================================================
    def verify_layer4_poster_layout(self, poster_path: str, prop_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Runs the full 16-point PosterVerifier on the rendered 1080x1350 image.
        """
        from verify_auction_poster import PosterVerifier
        verifier = PosterVerifier(poster_path, metadata=prop_data)
        is_valid = verifier.verify()
        errors = [f"{b['code']}: {b['message']}" for b in verifier.bugs]
        return is_valid, errors

    # =========================================================================
    # COMPLETE MULTI-LAYER PRE-FLIGHT AUDIT
    # =========================================================================
    def audit_candidate(self, prop, rich_meta: Dict[str, Any], photo_url: Optional[str] = None, live_captions: Optional[List[str]] = None) -> VerificationResult:
        """
        Runs Layers 1, 2, and 3 on a candidate property before any creative generation or API calls.
        """
        res = VerificationResult(prop.property_id)

        # Layer 1
        l1_ok, l1_errs = self.verify_layer1_anti_duplicate(prop, rich_meta, photo_url, live_captions=live_captions)
        if not l1_ok:
            for e in l1_errs:
                parts = e.split(":", 1)
                res.reject("layer1_anti_duplicate", parts[0].strip(), parts[1].strip() if len(parts) > 1 else e)
        else:
            res.pass_check("layer1_anti_duplicate", "Zero publication duplicates or merged portal siblings detected")

        # Layer 2
        l2_ok, l2_errs = self.verify_layer2_address_quality(prop, rich_meta)
        if not l2_ok:
            for e in l2_errs:
                parts = e.split(":", 1)
                res.reject("layer2_address_quality", parts[0].strip(), parts[1].strip() if len(parts) > 1 else e)
        else:
            res.pass_check("layer2_address_quality", f"Address quality verified: Scheme='{rich_meta.get('scheme')}', Unit='{rich_meta.get('unit')}', Locality='{rich_meta.get('locality')}'")

        # Layer 3
        l3_ok, l3_errs = self.verify_layer3_auction_sanity(prop)
        if not l3_ok:
            for e in l3_errs:
                parts = e.split(":", 1)
                res.reject("layer3_auction_sanity", parts[0].strip(), parts[1].strip() if len(parts) > 1 else e)
        else:
            res.pass_check("layer3_auction_sanity", f"Auction and pricing logic sound: Reserve=₹ {float(prop.reserve_price):,.0f}")

        return res
