import math
import os
import re
from datetime import datetime, date
from pathlib import Path
from PIL import Image
import numpy as np


class CarouselVerifier:
    def __init__(self):
        self.audit_log = []

    def verify_property_data(self, prop, theme_type="locality", theme_val="Nikol"):
        """
        Validates individual property data against strict business & legal rules.
        Returns: (is_valid: bool, issues: list)
        """
        issues = []
        p_id = prop.get("property_id") or "UNKNOWN"

        # 1. Financial Sanity
        res_price = float(prop.get("reserve_price") or 0)
        if res_price <= 0:
            issues.append(f"Invalid reserve price: ₹{res_price}")
        if res_price < 100000:
            issues.append(f"Unrealistically low reserve price: ₹{res_price}")

        # 2. Date Verification (Auction date must not be in past)
        raw_date = prop.get("auction_date")
        if raw_date:
            today = date.today()
            s = str(raw_date).strip()
            parsed = False
            for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d %b %Y', '%d %B %Y'):
                try:
                    d = datetime.strptime(s[:11].strip(), fmt).date()
                    if d < today:
                        issues.append(f"Expired auction date ({d} < {today})")
                    parsed = True
                    break
                except (ValueError, TypeError):
                    continue
            if not parsed:
                # If date format cannot be parsed, log warning but do not hard-block if year is current/next
                if "2024" in s or "2025" in s:
                    issues.append(f"Old auction year in date: {s}")

        # 3. Theme-Specific Validation
        if theme_type == "locality":
            loc_req = str(theme_val).lower().strip()
            title = str(prop.get("title") or "").lower()
            desc = str(prop.get("description") or "").lower()
            loc_field = str(prop.get("locality") or "").lower()
            if loc_req not in title and loc_req not in desc and loc_req not in loc_field:
                issues.append(f"Locality mismatch: '{theme_val}' not found in title, description, or locality field")

        elif theme_type == "physical_possession":
            pos = str(prop.get("possession_type") or "").lower()
            if "physical" not in pos:
                issues.append(f"Possession mismatch: expected Physical Possession, got '{pos}'")

        elif theme_type == "under_25l":
            if res_price > 2500000:
                issues.append(f"Budget mismatch: reserve price ₹{res_price:,.0f} exceeds ₹25 Lakhs limit")

        elif theme_type == "commercial":
            cat = str(prop.get("asset_category") or prop.get("property_type") or "").lower()
            if not any(k in cat for k in ["commercial", "shop", "office", "retail", "showroom", "godown", "warehouse"]):
                issues.append(f"Category mismatch: expected Commercial asset, got '{cat}'")

        return len(issues) == 0, issues

    def verify_slide_image(self, slide_path, slide_type="spotlight"):
        """
        Performs visual & structural inspection on generated 1080x1350 PNG slide.
        """
        p = Path(slide_path)
        issues = []
        if not p.exists():
            return False, [f"Slide file missing: {slide_path}"]

        try:
            img = Image.open(p).convert("RGB")
            w, h = img.size

            # 1. Exact Resolution Check
            if (w, h) != (1080, 1350):
                issues.append(f"Invalid dimensions: expected (1080, 1350), got ({w}, {h})")

            # 2. Aspect Ratio (4:5 vertical)
            aspect = w / h
            if abs(aspect - 0.8) > 0.01:
                issues.append(f"Invalid aspect ratio: {aspect:.3f} (expected 0.80)")

            # 3. Hero Photo Box Integrity (for spotlight slides)
            if slide_type == "spotlight":
                # Crop the photo box region (40, 230, 1040, 830)
                box_photo = img.crop((50, 240, 1030, 820))
                arr = np.array(box_photo)
                std_dev = np.std(arr)
                if std_dev < 18.0:
                    issues.append(f"Low image detail in photo zone (std_dev={std_dev:.1f} < 18.0). Possible blank or corrupted image.")

            # 4. Canvas Boundary Contrast Check (Header and Footer should not be pure blank)
            top_bar = img.crop((0, 0, 1080, 100))
            if np.std(np.array(top_bar)) < 8.0:
                issues.append("Header zone lacks expected brand/logo contrast")

            bot_bar = img.crop((0, 1200, 1080, 1350))
            if np.std(np.array(bot_bar)) < 8.0:
                issues.append("Footer zone lacks expected text/CTA contrast")

        except Exception as e:
            issues.append(f"Error verifying image: {e}")

        return len(issues) == 0, issues

    def verify_carousel_album(self, properties, slide_paths, theme_type="locality", theme_val="Nikol"):
        """
        Comprehensive audit across all properties and generated slides.
        """
        report = {
            "theme_type": theme_type,
            "theme_val": theme_val,
            "total_properties": len(properties),
            "total_slides": len(slide_paths),
            "property_audits": [],
            "slide_audits": [],
            "passed": True,
            "errors": []
        }

        # 1. Slide Count Check (Meta requires 2 to 10 slides)
        if len(slide_paths) < 2 or len(slide_paths) > 10:
            report["passed"] = False
            report["errors"].append(f"Slide count ({len(slide_paths)}) violates Meta Carousel bounds (2 to 10).")

        # 2. Verify Data for each property
        for p in properties:
            ok, p_issues = self.verify_property_data(p, theme_type, theme_val)
            report["property_audits"].append({
                "property_id": p.get("property_id"),
                "passed": ok,
                "issues": p_issues
            })
            if not ok:
                report["passed"] = False
                report["errors"].extend(p_issues)

        # 3. Verify each generated slide image
        for idx, sp in enumerate(slide_paths):
            stype = "cover" if idx == 0 else ("closing" if idx == len(slide_paths) - 1 else "spotlight")
            ok, s_issues = self.verify_slide_image(sp, stype)
            report["slide_audits"].append({
                "slide": Path(sp).name,
                "type": stype,
                "passed": ok,
                "issues": s_issues
            })
            if not ok:
                report["passed"] = False
                report["errors"].extend(s_issues)

        return report
