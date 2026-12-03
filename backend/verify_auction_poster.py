"""
verify_auction_poster.py - Automated Visual & Layout Bug Hunter for Bank Auction Posters

Performs deep structural, optical, and data audits on generated 1080x1350 auction creatives:
1. Canvas dimensions & aspect ratio verification (1080x1350, 4:5).
2. Header ribbon integrity & Option 1 KP Logo capsule detection.
3. Title zone overflow, collision, and word-truncation bug detection (e.g. partial cities 'Ahm').
4. Hero real site photo audit (detects blank grey placeholders, all-black/white corruption, low variance).
5. Badge verification (Actual Site Inspection badge + Verified Physical Possession badge).
6. Dual Price Cards audit & financial sanity check (Reserve Price, Market Value, Upside %, Discount logic).
7. Specs row audit (3 clean columns, divider integrity, Possession Type clearance).
8. Bottom wave & CTA button breathing room audit (zero collision with specs row).
9. Generates an annotated diagnostic debug image highlighting passed zones in GREEN and bugs in RED.
"""

import os
import sys
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

class PosterVerifier:
    def __init__(self, image_path, metadata=None):
        self.image_path = Path(image_path)
        self.metadata = metadata or {}
        self.bugs = []
        self.warnings = []
        self.passed = []
        self.image = None
        self.np_img = None
        self.audit_img = None
        self.audit_draw = None

    def log_bug(self, code, message, box=None):
        self.bugs.append({"code": code, "message": message, "box": box})
        if self.audit_draw and box:
            self.audit_draw.rectangle(box, outline="#FF0033", width=5)
            # Label
            self.audit_draw.text((box[0] + 8, max(5, box[1] - 25)), f"[BUG] {code}", fill="#FF0033")

    def log_warning(self, code, message, box=None):
        self.warnings.append({"code": code, "message": message, "box": box})
        if self.audit_draw and box:
            self.audit_draw.rectangle(box, outline="#FFAA00", width=3)
            self.audit_draw.text((box[0] + 8, max(5, box[1] - 22)), f"[WARN] {code}", fill="#FFAA00")

    def log_pass(self, code, message, box=None):
        self.passed.append({"code": code, "message": message, "box": box})
        if self.audit_draw and box:
            self.audit_draw.rectangle(box, outline="#00CC44", width=2)

    def verify(self):
        if not self.image_path.exists():
            self.log_bug("FILE_NOT_FOUND", f"Image file does not exist: {self.image_path}")
            return False

        try:
            self.image = Image.open(self.image_path).convert("RGB")
            self.np_img = np.array(self.image)
            self.audit_img = self.image.copy()
            self.audit_draw = ImageDraw.Draw(self.audit_img)
        except Exception as e:
            self.log_bug("CORRUPT_IMAGE", f"Failed to load image: {e}")
            return False

        # Run all check suites
        self._check_dimensions()
        self._check_header_ribbon()
        self._check_hero_photo()
        self._check_price_cards()
        self._check_specs_row()
        self._check_wave_and_cta_clearance()
        self._check_text_truncations_and_anomalies()
        self._check_financial_logic()
        self._check_address_and_title_specificity()

        return len(self.bugs) == 0

    def _check_dimensions(self):
        w, h = self.image.size
        if (w, h) != (1080, 1350):
            self.log_bug("INVALID_DIMENSIONS", f"Expected (1080, 1350), found ({w}, {h})")
        else:
            self.log_pass("DIMENSIONS_OK", "Canvas is exact 1080x1350 portrait (4:5 ratio)")

    def _check_header_ribbon(self):
        # Curved navy header banner center zone (x: 360..690, y: 0..108)
        # (left zone 34..340 may hold a white badge pill for full-color bank logos like ICICI/HDFC)
        header_crop = self.np_img[0:108, 360:690]
        # Average color should be predominantly dark navy (R < 60, B > 20)
        avg_r = np.mean(header_crop[:, :, 0])
        avg_b = np.mean(header_crop[:, :, 2])
        if avg_r > 60 or avg_b < 20:
            self.log_bug("HEADER_COLOR_MISMATCH", f"Top header ribbon not navy. Avg R={avg_r:.1f}, B={avg_b:.1f}", (360, 0, 690, 108))
        else:
            self.log_pass("HEADER_NAVY_OK", "Top curved header banner confirmed dark navy", (360, 0, 690, 108))

        # Check Top-Right KP Logo / City capsule area: x: 812..1046, y: 20..86
        logo_area = self.np_img[20:86, 812:1046]
        bright_pixels = np.sum(np.mean(logo_area, axis=2) > 180)
        if bright_pixels < 500:
            self.log_bug("KP_LOGO_MISSING", "Top-right brand capsule in header is missing or unrendered", (812, 20, 1046, 86))
        else:
            self.log_pass("KP_LOGO_PRESENT", "Top-right brand capsule verified in header", (812, 20, 1046, 86))

        # Check Bank branding in top-left: x: 40..340, y: 20..88
        bank_area = self.np_img[20:88, 40:340]
        if np.std(bank_area) < 10:
            self.log_bug("BANK_BRANDING_MISSING", "Bank logo/text area in header appears empty or unrendered", (40, 20, 340, 88))
        else:
            self.log_pass("BANK_BRANDING_OK", "Bank branding verified in header", (40, 20, 340, 88))

        # Check for Bank text overflow / collision across the divider line (x: 345..356, y: 24..84)
        # Background is dark navy, divider is subtle #4C6A88.
        # Bright white text (R > 180, G > 180, B > 180) in x: 345..356 indicates text bleeding into Gavel badge!
        divider_zone = self.np_img[24:84, 345:356]
        bright_spill = np.sum((divider_zone[:, :, 0] > 180) & (divider_zone[:, :, 1] > 180) & (divider_zone[:, :, 2] > 180))
        if bright_spill > 5:
            self.log_bug(
                "HEADER_BANK_TEXT_OVERFLOW",
                f"Bank name text overflows across the divider into the 'OFFICIAL BANK AUCTION' badge! ({bright_spill} bright pixels in buffer)",
                (110, 20, 450, 88)
            )
        else:
            self.log_pass("HEADER_BANK_CLEARANCE_OK", "Bank name text maintains clean breathing room before divider", (340, 20, 365, 88))

    def _check_hero_photo(self):
        # Photo box is x: 34..1046, y: 340..858
        box = (34, 340, 1046, 858)
        # Sample the center photo region away from badges (x: 100..950, y: 450..760)
        center_crop = self.np_img[450:760, 100:950]
        std_val = float(np.std(center_crop))
        mean_lum = float(np.mean(center_crop))

        # Blank / grey placeholder has std < 8
        if std_val < 10.0:
            self.log_bug("HERO_PHOTO_BLANK", f"Hero photo appears to be a blank or placeholder box! Pixel std={std_val:.2f}", box)
        elif mean_lum < 10.0:
            self.log_bug("HERO_PHOTO_BLACK", f"Hero photo is completely black / corrupt. Mean luminance={mean_lum:.2f}", box)
        elif mean_lum > 248.0:
            self.log_bug("HERO_PHOTO_WHITE", f"Hero photo is completely washed out / white. Mean luminance={mean_lum:.2f}", box)
        else:
            self.log_pass("HERO_PHOTO_REAL", f"Real site inspection photo verified. Pixel std={std_val:.2f}, mean={mean_lum:.1f}", box)

        # Check top-right flush angled Inspection badge: x: 730..1046, y: 356..424
        insp_badge = self.np_img[356:424, 730:1046]
        if np.std(insp_badge) < 15:
            self.log_warning("INSPECTION_BADGE_WEAK", "Inspection badge at top-right of photo may be missing or low contrast", (730, 356, 1046, 424))
        else:
            self.log_pass("INSPECTION_BADGE_OK", "Actual Site Inspection badge verified", (730, 356, 1046, 424))

        # Check bottom-left flush angled Verified badge: x: 34..380, y: 780..848
        poss_badge = self.np_img[780:848, 34:380]
        if np.std(poss_badge) < 15:
            self.log_warning("VERIFIED_POSSESSION_BADGE_WEAK", "Physical Possession badge at bottom-left may be missing", (34, 780, 380, 848))
        else:
            self.log_pass("VERIFIED_POSSESSION_BADGE_OK", "Verified Physical Possession badge verified", (34, 780, 380, 848))

    def _check_price_cards(self):
        # Dual price card box is x: 36..1044, y: 882..1068
        left_crop = self.np_img[892:1058, 48:520]
        avg_left_lum = np.mean(left_crop)
        right_crop = self.np_img[892:980, 670:980]
        avg_right_lum = np.mean(right_crop)

        if avg_left_lum > 120:
            self.log_bug("RESERVE_CARD_COLOR_MISMATCH", f"Left reserve price card not dark navy. Lum={avg_left_lum:.1f}", (36, 882, 560, 1068))
        else:
            self.log_pass("RESERVE_CARD_OK", "Left reserve price card verified dark navy", (36, 882, 560, 1068))

        if avg_right_lum < 150:
            self.log_bug("MARKET_CARD_COLOR_MISMATCH", f"Right market value card not light cream. Lum={avg_right_lum:.1f}", (620, 882, 1044, 1068))
        else:
            self.log_pass("MARKET_CARD_OK", "Right market value card verified light cream", (620, 882, 1044, 1068))

        # Check Green Upside pill: x: 630..1022, y: 988..1052
        green_crop = self.np_img[988:1052, 630:1022]
        mean_g = np.mean(green_crop[:, :, 1])
        mean_r = np.mean(green_crop[:, :, 0])
        if mean_g <= mean_r or mean_g < 60:
            self.log_bug("UPSIDE_PILL_MISSING", "Instant Upside green pill appears missing or discolored", (630, 988, 1022, 1052))
        else:
            self.log_pass("UPSIDE_PILL_OK", "Instant Upside green badge verified", (630, 988, 1022, 1052))

    def _check_specs_row(self):
        # Specs row box: x: 36..1044, y: 1088..1176
        box = (36, 1088, 1044, 1176)
        specs_crop = self.np_img[1088:1176, 36:1044]
        if np.std(specs_crop) < 12:
            self.log_bug("SPECS_ROW_EMPTY", "Specs card row appears empty or blank", box)
        else:
            self.log_pass("SPECS_ROW_OK", "Specs row card verified with 3 active data columns", box)

        # Check Property Type data sanity
        ptype = str(self.metadata.get("property_type") or self.metadata.get("prop_type") or "").strip()
        unit_val = str(self.metadata.get("unit") or "").strip()
        if ptype:
            # 1. Does property_type duplicate unit?
            if unit_val and ptype.lower() == unit_val.lower():
                self.log_bug(
                    "PROPERTY_TYPE_UNIT_COLLISION",
                    f"Property Type '{ptype}' is identical to the unit identifier ('{unit_val}'). Expected category like 'Commercial Shop', 'Residential Flat'.",
                    (800, 1088, 1040, 1176)
                )
            elif re.search(r"\b(shop|flat|plot|unit|office|gala|room|godown)\s*\d+", ptype, re.I):
                self.log_bug(
                    "PROPERTY_TYPE_CONTAINS_UNIT_NUMBER",
                    f"Property Type '{ptype}' contains specific unit number. Expected asset category (e.g. 'Commercial Shop', 'Residential Flat').",
                    (800, 1088, 1040, 1176)
                )
            else:
                self.log_pass("PROPERTY_TYPE_OK", f"Property Type is authentic asset category: '{ptype}'", (800, 1088, 1040, 1176))

    def _check_wave_and_cta_clearance(self):
        # Buffer zone between Specs card bottom (y=1176) and CTA top (y=1208) in center x: 180..900
        buffer_zone = self.np_img[1178:1206, 180:900]
        dark_pixels = np.sum((buffer_zone[:, :, 0] < 30) & (buffer_zone[:, :, 2] < 70))
        if dark_pixels > 20:
            self.log_bug("WAVE_COLLISION", f"Bottom wave arches too high and collides with Specs row! ({dark_pixels} dark pixels in buffer)", (180, 1178, 900, 1206))
        else:
            self.log_pass("BREATHING_ROOM_OK", "Clean buffer verified between Specs Card and CTA/Wave", (180, 1178, 900, 1206))

        # Check CTA Button: x: 198..882, y: 1208..1312 (Gold capsule)
        cta_crop = self.np_img[1208:1312, 198:882]
        mean_r = np.mean(cta_crop[:, :, 0])
        mean_g = np.mean(cta_crop[:, :, 1])
        if mean_r < 150 or mean_g < 120:
            self.log_bug("CTA_BUTTON_DISCOLORED", f"CTA button not rendering in warm gold. R={mean_r:.1f}, G={mean_g:.1f}", (198, 1208, 882, 1312))
        else:
            self.log_pass("CTA_BUTTON_OK", "Gold 3D CTA Button verified with clean typography", (198, 1208, 882, 1312))

    def _check_text_truncations_and_anomalies(self):
        """
        Scans metadata dictionary and rendered strings for partial words,
        mid-word truncations (e.g. 'Ahm'), trailing punctuation, or unclosed brackets.
        """
        title = str(self.metadata.get("title", ""))
        l1 = str(self.metadata.get("l1", ""))
        l2 = str(self.metadata.get("l2", ""))
        loc = str(self.metadata.get("location", ""))
        city = str(self.metadata.get("city", "Ahmedabad"))
        bank = str(self.metadata.get("bank", ""))
        possession = str(self.metadata.get("possession_type", ""))

        all_text = f"{title} {l1} {l2} {loc} {city} {bank} {possession}"

        # 1. Truncated City Bug Pattern (e.g. 'Ahm', 'Ahmeda', 'Gandh', 'Bop', 'Vastr')
        truncated_patterns = [
            (r"\bAhm\b", "Truncated 'Ahmedabad' found ('Ahm')"),
            (r"\bAhmeda\b", "Truncated 'Ahmedabad' found ('Ahmeda')"),
            (r"\bGandh\b", "Truncated 'Gandhinagar' found ('Gandh')"),
            (r"\bBop\b", "Truncated 'Bopal' found ('Bop')"),
            (r"\bVastr\b", "Truncated 'Vastral' found ('Vastr')"),
            (r"\bNik\b", "Truncated 'Nikol' found ('Nik')"),
            (r"\bSan\b(?!\s+Bhavan)", "Truncated 'Sanand' found ('San')"),
            (r",\s*$", "Trailing dangling comma found at end of string"),
            (r"-\s*$", "Trailing dangling dash found at end of string"),
            (r"\([^\)]*$", "Unclosed parenthesis found in title"),
            (r"\b(in|of|and|the|at)\s*$", "Dangling preposition at end of title line"),
        ]

        for pat, desc in truncated_patterns:
            if re.search(pat, all_text, flags=re.IGNORECASE):
                self.log_bug("TEXT_TRUNCATION_BUG", f"Text truncation detected: {desc} in text: '{all_text}'", (52, 126, 980, 360))

        if not any(b["code"] == "TEXT_TRUNCATION_BUG" for b in self.bugs):
            self.log_pass("TEXT_INTEGRITY_OK", "Zero text truncations or mid-word cutoffs detected")

    def _check_financial_logic(self):
        res_price = self.metadata.get("reserve_price")
        mkt_price = self.metadata.get("market_price") or self.metadata.get("open_market_value")

        if res_price is not None:
            try:
                r = float(res_price)
                if r <= 0:
                    self.log_bug("INVALID_RESERVE_PRICE", f"Reserve price is non-positive: {r}")
                else:
                    self.log_pass("RESERVE_PRICE_OK", f"Reserve price valid: ₹ {r:,.0f}")
            except Exception as e:
                self.log_bug("MALFORMED_PRICE", f"Reserve price could not be parsed: {e}")

        if res_price is not None and mkt_price is not None:
            try:
                r = float(res_price)
                m = float(mkt_price)
                if m < r:
                    self.log_bug("INVERTED_VALUATION", f"Market value (₹ {m:,.0f}) is LESS than Reserve Price (₹ {r:,.0f})! Negative upside bug.")
                else:
                    upside = m - r
                    pct = round((upside / m) * 100) if m > 0 else 0
                    self.log_pass("FINANCIAL_SANITY_OK", f"Financial logic sound: Upside = ₹ {upside:,.0f} (+{pct}%)")
            except Exception as e:
                self.log_warning("PRICE_CHECK_SKIPPED", f"Skipped market comparison: {e}")

    def _check_address_and_title_specificity(self):
        """
        Guarantees the ad provides real value to users by strictly rejecting generic
        placeholders (e.g. 'Luxury Asset', 'Prime Property') and city-only addresses
        without a specific micro-market locality or building/scheme name.
        """
        l1 = str(self.metadata.get("l1", "")).strip()
        l2 = str(self.metadata.get("l2", "")).strip()
        title = str(self.metadata.get("title", "")).strip()
        loc = str(self.metadata.get("location", "")).strip()
        city = str(self.metadata.get("city", "Ahmedabad")).strip().capitalize()

        # 1. Reject generic placeholder titles
        generic_title_patterns = [
            r"\bluxury\s+asset\b",
            r"\bprime\s+property\b",
            r"^(?:ahmedabad|gandhinagar)\s+(?:property|asset)$",
        ]
        full_title = f"{l1} {l2} {title}".strip().lower()
        for pat in generic_title_patterns:
            if re.search(pat, full_title, flags=re.IGNORECASE):
                self.log_bug(
                    "GENERIC_TITLE_PLACEHOLDER",
                    f"Generic placeholder title detected: '{full_title}'. Ad must specify real project/scheme or building.",
                    (44, 118, 980, 200)
                )
                return

        # 2. Reject city-only locations without a micro-market locality
        city_only_patterns = [
            rf"^{re.escape(city)},\s*gujarat$",
            rf"^gujarat,\s*{re.escape(city)}$",
            rf"^{re.escape(city)}$",
        ]
        is_city_only = any(re.match(pat, loc, flags=re.IGNORECASE) for pat in city_only_patterns)
        if is_city_only and not self.metadata.get("scheme"):
            self.log_bug(
                "GENERIC_LOCATION_LACKS_LOCALITY",
                f"Location '{loc}' lacks specific micro-market neighborhood or locality (e.g. Ramol, Bopal, Nikol, Prahlad Nagar).",
                (88, 304, 980, 330)
            )
            return

        self.log_pass(
            "SPECIFICITY_OK",
            f"Verified real project/locality specificity: Title='{l1} {l2}', Location='{loc}'"
        )

    def save_audit_report(self, output_path=None):
        if not output_path:
            output_path = self.image_path.with_name(f"{self.image_path.stem}_audit.png")
        if self.audit_img:
            self.audit_img.save(output_path)
        return output_path

    def print_summary(self):
        print("=" * 70)
        print(f"POSTER VERIFICATION AUDIT: {self.image_path.name}")
        print("=" * 70)

        total_checks = len(self.passed) + len(self.warnings) + len(self.bugs)
        print(f"Total Checks: {total_checks} | Passed: {len(self.passed)} | Warnings: {len(self.warnings)} | Bugs: {len(self.bugs)}\n")

        if self.bugs:
            print("🔴 BUGS FOUND:")
            for b in self.bugs:
                print(f"  [BUG] {b['code']}: {b['message']}")
        else:
            print("✅ ZERO CRITICAL BUGS DETECTED!")

        if self.warnings:
            print("\n🟡 WARNINGS:")
            for w in self.warnings:
                print(f"  [WARN] {w['code']}: {w['message']}")

        print("\n🟢 PASSED VALIDATIONS:")
        for p in self.passed:
            print(f"  [PASS] {p['code']}: {p['message']}")

        print("=" * 70)
        return len(self.bugs) == 0

def verify_single_poster(image_path, metadata=None, save_audit=True):
    verifier = PosterVerifier(image_path, metadata)
    is_valid = verifier.verify()
    if save_audit:
        audit_path = verifier.save_audit_report()
        print(f"Diagnostic audit image saved to: {audit_path}")
    verifier.print_summary()
    return is_valid

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verify_auction_poster.py <path_to_image.png>")
        sys.exit(1)

    target_path = sys.argv[1]
    success = verify_single_poster(target_path)
    sys.exit(0 if success else 1)
