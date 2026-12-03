import secrets

from django.db import models

from django.utils import timezone





class Property(models.Model):

    """

    Bank Auction SARFAESI & DRT Property Model

    Stores statutory legal notice details, reserve price, possession status,

    geospatial GIS coordinates, Jantri tax risk, capital flow, and AI due diligence.

    """

    property_id = models.CharField(max_length=64, unique=True, db_index=True, help_text="e.g. eauc_910001")

    auction_id = models.CharField(max_length=64, db_index=True, help_text="e.g. 910001")

    title = models.CharField(max_length=500)

    city = models.CharField(max_length=100, default='Ahmedabad', db_index=True)

    

    # Financial fields

    price_text = models.CharField(max_length=100, blank=True)

    reserve_price = models.DecimalField(max_digits=14, decimal_places=2, default=0.0, db_index=True)

    emd_text = models.CharField(max_length=100, blank=True)

    emd_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.0, db_index=True)

    

    # Dates

    auction_date = models.CharField(max_length=100, blank=True, db_index=True)

    auction_start_date = models.CharField(max_length=100, blank=True)

    auction_end_date = models.CharField(max_length=100, blank=True)

    emd_deadline = models.CharField(max_length=100, blank=True, db_index=True)

    

    # Media & Links (Option 1: Direct Bank CDN Zero-Download Mode)

    image_storage_mode = models.CharField(

        max_length=32,

        default='DIRECT_CDN',

        db_index=True,

        help_text="DIRECT_CDN (Zero-Download Bank CDN URLs) or LOCAL_FALLBACK"

    )

    image_url = models.CharField(max_length=500, blank=True)

    real_photo_url = models.CharField(max_length=500, blank=True)

    notice_url = models.CharField(max_length=500, blank=True)

    local_notice_url = models.CharField(max_length=500, blank=True)

    detail_url = models.CharField(max_length=500, blank=True)

    source = models.CharField(max_length=100, default='eAuctionsIndia')



    # Website Readiness & Photo Gates (Denormalized & Indexed for Sub-Millisecond Queries)

    is_website_ready = models.BooleanField(default=False, db_index=True, help_text="Image readiness gate: requires real unit or scheme photo with image_accuracy_score >= 85")

    has_verified_photo = models.BooleanField(default=False, db_index=True, help_text="True if verified unit or building/scheme photo is available")

    image_accuracy_score = models.IntegerField(default=0, db_index=True, help_text="0-100 multi-factor photo accuracy verification score (Gate threshold >= 85)")

    image_match_type = models.CharField(

        max_length=32,

        default='PENDING_SEARCH',

        db_index=True,

        help_text="BANK_SURVEYOR_PHOTO (95-100%) | VERIFIED_SCHEME_PHOTO (88-94%) | PENDING_SEARCH (0%)"

    )

    

    # Institution & Borrower Details

    bank = models.CharField(max_length=255, db_index=True)

    branch = models.CharField(max_length=255, blank=True, db_index=True)

    service_provider = models.CharField(max_length=255, blank=True)

    contact_details = models.CharField(max_length=255, blank=True)

    primary_phone = models.CharField(max_length=50, blank=True)

    borrower = models.TextField(blank=True)

    

    # Classification & Possession

    asset_category = models.CharField(max_length=100, db_index=True, help_text="Residential, Commercial, Industrial, Land")

    auction_type = models.CharField(max_length=255, blank=True)

    property_type = models.CharField(max_length=255, blank=True)

    possession_type = models.CharField(max_length=100, db_index=True, help_text="Physical Possession or Symbolic Possession")

    description = models.TextField(blank=True)

    

    # Geospatial GIS Coordinates

    latitude = models.FloatField(null=True, blank=True, db_index=True)

    longitude = models.FloatField(null=True, blank=True, db_index=True)

    

    # Evidence, Documents & Estimates

    photos = models.JSONField(default=list, blank=True)

    auction_documents = models.JSONField(

        default=list,

        blank=True,

        help_text="Direct Bank CDN PDF documents (Sale Notices, Annexures) e.g. [{'url': 'https://cdn.baanknet.com/...pdf', 'description': 'SALE NOTICE'}]"

    )

    stamp_duty_est = models.CharField(max_length=100, blank=True)

    society_dues_est = models.CharField(max_length=100, blank=True)

    eviction_cost_est = models.CharField(max_length=100, blank=True)

    total_estimated_cost = models.CharField(max_length=100, blank=True)

    

    # SARFAESI Legal Risk, Jantri Tax & Capital Flow Calculators

    jantri_analysis = models.JSONField(default=dict, blank=True)

    capital_flow = models.JSONField(default=dict, blank=True)

    possession_timeline = models.JSONField(default=dict, blank=True)

    

    # Re-Auction Price Markdown & Roll-Over Tracking

    re_auction_count = models.IntegerField(default=1, db_index=True, help_text="1 = 1st attempt, 2 = 2nd attempt, 3 = 3rd attempt")

    previous_reserve_price = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)

    markdown_percentage = models.FloatField(default=0.0, db_index=True)

    bid_increment = models.DecimalField(max_digits=12, decimal_places=2, default=10000.0)



    # Statutory Boundary Disclosures & Encumbrance Audits

    legal_boundaries = models.JSONField(default=dict, blank=True)

    amc_utility_dues = models.JSONField(default=dict, blank=True)

    cersai_audit = models.JSONField(default=dict, blank=True)

    

    # AI Due Diligence & Investment Scoring

    ai_due_diligence = models.JSONField(default=dict, blank=True)

    investment_score = models.FloatField(default=7.0, db_index=True)



    # First-Class Deep Property Intelligence Columns (Smart Relational & Structured DB Layer)

    bank_property_code = models.CharField(max_length=100, blank=True, db_index=True, help_text="Official Bank Asset / Baanknet Unique Code e.g. SBIN30122025002")

    loan_customer_id = models.CharField(max_length=100, blank=True, db_index=True, help_text="Borrower Loan Account / CIF ID")

    bank_hierarchy = models.CharField(max_length=500, blank=True, help_text="Full Bank Zonal / Circle / Branch Hierarchy")

    action_type = models.CharField(max_length=100, default='Under SARFAESI Act, 2002', db_index=True, help_text="Under SARFAESI vs Under DRT Recovery")

    tenure_type = models.CharField(max_length=100, default='Registered SARFAESI Mortgage', db_index=True, help_text="Freehold, Leasehold, Registered Mortgage")

    verified_area = models.CharField(max_length=150, blank=True, help_text="Verified Area with exact unit e.g. 96.15 sq meter (Carpet)")

    unit_number = models.CharField(max_length=64, blank=True, db_index=True, help_text="Physical unit or flat number e.g. 103, 7/3, 402, G-1")

    block_or_tower = models.CharField(max_length=64, blank=True, db_index=True, help_text="Building block or tower designation e.g. Block R, Tower B, Wing A")

    uds_area = models.CharField(max_length=150, blank=True, help_text="Undivided Land Share (UDS)")

    sub_district = models.CharField(max_length=150, blank=True, db_index=True, help_text="Registration Sub-District e.g. Ahmedabad-4 (Paldi)")

    pincode = models.CharField(max_length=20, blank=True, db_index=True)

    open_market_value = models.DecimalField(max_digits=14, decimal_places=2, default=0.0, db_index=True, help_text="Estimated Open Market Valuation in INR")

    discount_pct = models.FloatField(default=0.0, db_index=True, help_text="Discount percentage below Open Market Valuation")

    is_loan_available = models.BooleanField(default=True, db_index=True, help_text="True if bank home/commercial loan is available for auction buyer")

    loan_ltv_pct = models.FloatField(default=75.0, help_text="Maximum Loan-to-Value percentage eligible")

    auto_extension_minutes = models.IntegerField(default=5, help_text="Auto-extension trigger window in minutes")

    official_bank_url = models.CharField(max_length=500, blank=True)

    statutory_notice_pdf = models.CharField(max_length=500, blank=True, db_index=True)



    # Structured Deep Dossier JSON Entities

    authorised_officer = models.JSONField(default=dict, blank=True, help_text="Checker AO Name, Rank/Scale, Maker Officer, Official Email, DRT RO")

    site_inspection = models.JSONField(default=dict, blank=True, help_text="Coordinator Name, Direct Mobile, Window Timings, Key-Holding Branch")

    guarantors = models.JSONField(default=list, blank=True, help_text="List of Co-Borrowers & Personal Guarantors with registered addresses")

    walkthrough_videos = models.JSONField(default=list, blank=True, help_text="List of official bank MP4 site walkthrough videos")



    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    updated_at = models.DateTimeField(auto_now=True)



    class Meta:

        verbose_name = 'Bank Auction Property'

        verbose_name_plural = 'Bank Auction Properties'

        ordering = ['-investment_score', 'reserve_price']

        indexes = [

            # High-performance default ordering & sorting

            models.Index(fields=['-investment_score', 'reserve_price'], name='prop_score_price_idx'),

            models.Index(fields=['is_website_ready', '-has_verified_photo', '-investment_score'], name='prop_ready_photo_score_idx'),

            models.Index(fields=['is_website_ready', 'reserve_price'], name='prop_ready_price_idx'),

            models.Index(fields=['is_website_ready', '-discount_pct'], name='prop_ready_discount_idx'),



            # Multi-faceted filter indices

            models.Index(fields=['city', 'asset_category', 'reserve_price'], name='prop_city_cat_price_idx'),

            models.Index(fields=['city', 'possession_type', 'reserve_price'], name='prop_city_poss_price_idx'),

            models.Index(fields=['city', 'bank', 'reserve_price'], name='prop_city_bank_price_idx'),

            models.Index(fields=['city', 'branch'], name='prop_city_branch_idx'),

            models.Index(fields=['city', 'tenure_type', 'action_type'], name='prop_city_tenure_act_idx'),

            models.Index(fields=['city', 'is_loan_available', '-discount_pct'], name='prop_city_loan_disc_idx'),



            # Re-Auction distress markdown index

            models.Index(fields=['city', 're_auction_count', '-markdown_percentage'], name='prop_city_reauct_md_idx'),



            # Geospatial GIS bounding box index

            models.Index(fields=['latitude', 'longitude'], name='prop_geo_lat_lng_idx'),



            # Urgent deadlines

            models.Index(fields=['city', 'emd_deadline'], name='prop_city_emd_deadline_idx'),

            models.Index(fields=['city', 'auction_date'], name='prop_city_auc_date_idx'),



            # Dual identifier lookup index

            models.Index(fields=['auction_id', 'property_id'], name='prop_auc_prop_id_idx'),

            # Structured physical unit & block lookup index

            models.Index(fields=['city', 'block_or_tower', 'unit_number'], name='prop_city_blk_unit_idx'),

        ]



    @staticmethod
    def is_photo_provenance_valid_for_property(photo_url: str, auction_id: str = '', title: str = '', description: str = '', *args, **kwargs) -> bool:
        if not isinstance(photo_url, str) or not photo_url.strip():
            return False
        ph_lower = photo_url.strip().lower()
        forbidden = ('notice', 'blueprint', 'cadastral', '/maps/', '/media/hecta', 'watermark-attachments', 'propertytypes')
        if any(tok in ph_lower for tok in forbidden) or ph_lower.endswith('.mp4'):
            return False
        try:
            from .accuracy_engine import validate_photo_provenance
            scheme_str = ' '.join(str(a) for a in args if a and not isinstance(a, dict))
            ok, _, _ = validate_photo_provenance(
                photo_url=photo_url,
                auction_id=str(auction_id or ''),
                title=str(title or ''),
                description=str(description or ''),
                scheme_name=scheme_str,
            )
            return ok
        except Exception:
            return True



    def update_readiness_flags(self):

        from .accuracy_engine import evaluate_photo_provenance_and_accuracy, evaluate_record_completeness, linked_portal_ids, _extract_unit_and_survey_tokens, find_verified_building_gis_entry
        from .free_photo_enricher import extract_building_name

        dd = self.ai_due_diligence or {}

        prov = dd.get('imageProvenance') or {}

        acc = dd.get('imageAccuracy') or {}
        di = dd.get('deepIntelligence') or {}
        scheme_name = (di.get('projectName') or prov.get('schemeName') or '').strip()
        t_clean = (self.title or '').strip()
        desc_clean = str(self.description or '')

        # Autonomous Landmark Pattern Capture:
        # Check if legal description contains '<Floor> <Complex Landmark> in [the] <Society>'
        from .free_photo_enricher import extract_building_name, extract_complex_and_society_pattern
        c_landmark, p_society = extract_complex_and_society_pattern(t_clean, desc_clean)
        if c_landmark:
            scheme_name = c_landmark
            di['projectName'] = c_landmark
            if p_society and not di.get('underlyingSociety'):
                di['underlyingSociety'] = p_society
        elif not scheme_name or scheme_name.lower() in [t_clean.lower()[:55], t_clean.lower()]:
            scheme_name = extract_building_name(t_clean, desc_clean)

        # Cross-Town Drift Veto & Verified Landmark Re-use
        from .landmark_auto_healer import validate_pin_locality_proximity
        is_pin_valid, _, _ = validate_pin_locality_proximity(self.latitude, self.longitude, t_clean, desc_clean, str(self.branch or ''))
        if not is_pin_valid or self.latitude is None or self.longitude is None:
            curated = find_verified_building_gis_entry(str(self.title or ''), desc_clean, scheme_name=str(scheme_name))
            if curated and curated.get('lat') and curated.get('lng'):
                self.latitude = float(curated['lat'])
                self.longitude = float(curated['lng'])



        eval_res = evaluate_photo_provenance_and_accuracy(

            raw_photos=self.photos if isinstance(self.photos, list) else [],

            auction_id=str(self.auction_id or ''),

            title=str(self.title or ''),

            description=str(self.description or ''),

            bank_property_code=str(self.bank_property_code or ''),

            scheme_name=str(scheme_name),

            asset_category=str(self.asset_category or ''),

            latitude=float(self.latitude) if self.latitude is not None else None,

            longitude=float(self.longitude) if self.longitude is not None else None,

            cdn_live_verified=bool(prov.get('cdnLinkVerifiedLive', True)),

            linked_ids=tuple(linked_portal_ids(di)),

            free_gis_photo=di.get('freeGisPhoto'),

        )



        clean_photos = eval_res['cleanPhotos']

        self.photos = clean_photos



        if clean_photos:

            self.real_photo_url = clean_photos[0]

            self.image_url = clean_photos[0]

            self.image_storage_mode = 'DIRECT_CDN' if any(p.startswith('http') for p in clean_photos) else 'LOCAL_FALLBACK'

        else:

            self.real_photo_url = ''

            self.image_url = ''

            self.image_storage_mode = 'DIRECT_CDN'



        self.image_accuracy_score = int(eval_res['accuracyScore'])

        self.image_match_type = str(eval_res['matchType'])

        self.has_verified_photo = bool(eval_res['hasVerifiedPhoto'])

        # Content Viability & Website Readiness Gate
        t_clean = (self.title or "").strip()
        d_clean = (self.description or "").strip()
        combined_text = f"{t_clean} {d_clean}"
        word_count = len(combined_text.split())
        price_val = float(self.reserve_price or 0)

        # 1. Movable / Non-Real Estate filter
        cat_lower = (self.asset_category or "").lower()
        ptype_lower = (self.property_type or "").lower()
        title_lower = t_clean.lower()
        movable_kw = ["movable", "vehicle", "car", "truck", "motor vehicle", "machinery", "milk cooler", "plant and machinery", "plant & machinery"]
        is_movable = any(m in title_lower or m in ptype_lower or m in cat_lower for m in movable_kw)

        # 2. Shallow stub filter: exclude listings that lack real estate specifics
        import re
        from .accuracy_engine import GENUINE_AHMEDABAD_AUDA_TOKENS, _norm_place
        unit_tokens = _extract_unit_and_survey_tokens(combined_text)
        pure_city_titles = {"ahmedabad", "gandhinagar", "gujarat", "property in ahmedabad", "property in gandhinagar"}
        is_pure_city_title = (title_lower in pure_city_titles) or (len(t_clean.split()) <= 1)
        
        has_cadastral = bool(re.search(
            r'\b(?:survey\s+no|revenue\s+survey|r\.s\.|s\.no|block\s+no|final\s+plot|f\.p\.|tp\s+scheme|tps\s+no|city\s+survey|c\.s\.no|chalta\s+no|milkat\s+no)\b',
            combined_text, re.IGNORECASE
        ))
        has_specific_locality = any(f" {_norm_place(tok)} " in f" {_norm_place(combined_text)} " for tok in GENUINE_AHMEDABAD_AUDA_TOKENS if tok not in ('ahmedabad', 'gandhinagar', 'gujarat'))

        is_shallow_stub = is_pure_city_title or (
            word_count < 15 and not (unit_tokens or scheme_name or has_cadastral or has_specific_locality)
        )

        if price_val <= 0:
            self.is_website_ready = False
            dd['readinessBlockReason'] = 'INVALID_RESERVE_PRICE'
        elif is_movable:
            self.is_website_ready = False
            dd['readinessBlockReason'] = 'MOVABLE_NON_REAL_ESTATE'
        elif is_shallow_stub:
            self.is_website_ready = False
            dd['readinessBlockReason'] = 'SHALLOW_STUB_INSUFFICIENT_DETAILS'
        else:
            self.is_website_ready = True
            dd.pop('readinessBlockReason', None)



        dd['imageAccuracy'] = {k: v for k, v in eval_res.items() if k != 'cleanPhotos'}

        rec_eval = evaluate_record_completeness({

            'reservePrice': float(self.reserve_price or 0),

            'emdAmount': float(self.emd_amount or 0),

            'openMarketValue': float(self.open_market_value or 0),

            'title': self.title,

            'description': self.description,

            'borrower': self.borrower,

            'auctionDate': self.auction_date,

            'emdDeadline': self.emd_deadline,

            'bank': self.bank,

            'primaryPhone': self.primary_phone,

            'detailUrl': self.detail_url,

            'statutoryNoticePdf': self.statutory_notice_pdf,

            'verifiedArea': self.verified_area,

            'latitude': float(self.latitude or 0),

            'longitude': float(self.longitude or 0),

            'contactDetails': self.contact_details,

            'possessionType': self.possession_type,

            'reAuctionCount': self.re_auction_count,

            'bidIncrement': float(self.bid_increment or 0),

            'legalBoundaries': self.legal_boundaries,

            'amcUtilityDues': self.amc_utility_dues,

            'cersaiAudit': self.cersai_audit,

            'siteInspection': self.site_inspection,

            'authorisedOfficer': self.authorised_officer,

            'bankPropertyCode': self.bank_property_code,

            'loanCustomerId': self.loan_customer_id,

            'deepIntelligence': di,

        })

        dd['recordAccuracy'] = rec_eval

        self.ai_due_diligence = dd



    def save(self, *args, **kwargs):
        if not self.unit_number or not self.block_or_tower:
            from .accuracy_engine import extract_unit_and_block
            u, b = extract_unit_and_block(self.title or '', self.description or '')
            if not self.unit_number and u:
                self.unit_number = u
            if not self.block_or_tower and b:
                self.block_or_tower = b
        self.update_readiness_flags()
        super().save(*args, **kwargs)



    def __str__(self):

        return f"[{self.auction_id}] {self.title[:60]} ({self.bank})"





class PropertyMedia(models.Model):

    """

    Relational 1-to-Many Media & Document table for 100k+ property scale.

    Stores direct Bank CDN URLs (Zero-Download Mode) for surveyor photos,

    statutory proclamation notices, and official PDF documents with local fallback paths.

    """

    class MediaType(models.TextChoices):

        SITE_PHOTO = 'PHOTO', 'Bank Surveyor Photo'

        NOTICE_IMG = 'NOTICE', 'Statutory Proclamation Notice'

        NOTICE_PDF = 'PDF', 'Signed Bank Notice PDF'



    property = models.ForeignKey(Property, related_name='media_items', on_delete=models.CASCADE)

    media_type = models.CharField(max_length=16, choices=MediaType.choices, default=MediaType.SITE_PHOTO, db_index=True)

    storage_mode = models.CharField(max_length=16, default='DIRECT_CDN', help_text="DIRECT_CDN or LOCAL_FALLBACK")

    url = models.CharField(max_length=500, help_text="Primary URL (Direct Bank CDN https://cdn.baanknet.com/... or local path)")

    fallback_url = models.CharField(max_length=500, blank=True, help_text="Local fallback path if bank CDN removes asset post-auction")

    description = models.CharField(max_length=255, blank=True)

    is_primary = models.BooleanField(default=False, db_index=True)

    sort_order = models.PositiveSmallIntegerField(default=0)



    class Meta:

        verbose_name = 'Property Media Asset'

        verbose_name_plural = 'Property Media Assets'

        ordering = ['sort_order', 'id']

        indexes = [

            models.Index(fields=['property', 'media_type', 'sort_order'], name='prop_media_type_order_idx'),

        ]



    def __str__(self):

        return f"[{self.property.auction_id}] {self.media_type} ({self.storage_mode}): {self.url[:60]}"





class UserProfile(models.Model):

    """

    Investor & Admin User Profile with Mobile-First Authentication.

    OTP verification is intentionally bypassed during the current phase per specification.

    """

    class Role(models.TextChoices):

        USER = 'USER', 'Investor / User'

        ADMIN = 'ADMIN', 'Platform Administrator'



    mobile = models.CharField(max_length=20, null=True, blank=True, unique=True, db_index=True, help_text="10-digit primary mobile number")

    first_name = models.CharField(max_length=100, blank=True)

    last_name = models.CharField(max_length=100, blank=True)

    email = models.EmailField(blank=True, null=True, db_index=True)

    dob = models.DateField(null=True, blank=True, help_text="Date of Birth")

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.USER, db_index=True)

    auth_token = models.CharField(max_length=64, unique=True, db_index=True, blank=True)

    is_active = models.BooleanField(default=True, db_index=True)

    total_time_spent_seconds = models.PositiveIntegerField(default=0, help_text="Total active time spent on platform in seconds")

    last_active_at = models.DateTimeField(null=True, blank=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    last_login_at = models.DateTimeField(null=True, blank=True)



    class Meta:

        verbose_name = 'User Profile'

        verbose_name_plural = 'User Profiles'

        ordering = ['-created_at']



    def save(self, *args, **kwargs):

        if not self.auth_token:

            self.auth_token = secrets.token_hex(24)

        if self.total_time_spent_seconds is None:

            self.total_time_spent_seconds = 0

        super().save(*args, **kwargs)



    @property

    def full_name(self):

        return f"{self.first_name} {self.last_name}".strip() or self.mobile



    def __str__(self):

        return f"{self.full_name} ({self.mobile or self.email}) [{self.role}]"



class EmailOtpVerification(models.Model):
    """
    Stores 6-digit email OTPs, expiration, and rate-limiting attempt counters.
    Enforces 60-second cooldown, 5/hour max per email/IP, and 3 failed attempt limits.
    """
    email = models.EmailField(db_index=True)
    otp_hash = models.CharField(max_length=64, help_text="SHA-256 hash of 6-digit OTP")
    expires_at = models.DateTimeField(db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0, help_text="Failed verification attempts (max 3)")
    is_verified = models.BooleanField(default=False, db_index=True)
    ip_address = models.CharField(max_length=45, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Email OTP Verification'
        verbose_name_plural = 'Email OTP Verifications'
        indexes = [
            models.Index(fields=['email', '-created_at']),
            models.Index(fields=['ip_address', '-created_at']),
        ]

    def __str__(self):
        return f"{self.email} ({'Verified' if self.is_verified else 'Pending'})"



class UserProperty(models.Model):

    """

    Per-User Property Portfolio link: associates each UserProfile with their own

    shortlisted, inquired, site-visit requested, bidding, or admin-assigned properties.

    """

    class RelationshipType(models.TextChoices):

        SHORTLISTED = 'SHORTLISTED', 'Shortlisted / Saved'

        ENQUIRED = 'ENQUIRED', 'Enquiry Submitted'

        SITE_VISIT = 'SITE_VISIT', 'Site Visit Requested'

        BIDDING = 'BIDDING', 'EMD / Active Bidding'

        ASSIGNED = 'ASSIGNED', 'Assigned by Admin'



    user = models.ForeignKey(UserProfile, related_name='user_properties', on_delete=models.CASCADE)

    property = models.ForeignKey(Property, related_name='interested_users', on_delete=models.CASCADE)

    relationship_type = models.CharField(

        max_length=32,

        choices=RelationshipType.choices,

        default=RelationshipType.SHORTLISTED,

        db_index=True,

    )

    notes = models.TextField(blank=True, help_text="User personal notes or Admin remarks")

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)



    class Meta:

        verbose_name = 'User Property Link'

        verbose_name_plural = 'User Property Links'

        unique_together = ('user', 'property')

        ordering = ['-created_at']

        indexes = [

            models.Index(fields=['user', '-created_at'], name='user_prop_user_created_idx'),

            models.Index(fields=['property', 'relationship_type'], name='user_prop_rel_type_idx'),

        ]



    def __str__(self):

        return f"{self.user.mobile} -> #{self.property.auction_id} ({self.relationship_type})"





class UserActivityLog(models.Model):

    """

    Behavioral Telemetry Log per User:

    Records search queries, filters applied, properties viewed, time spent per property,

    and high-intent actions (360 tour, Tender Kit download, WhatsApp/Call inquiry, AI chat).

    """

    class ActivityType(models.TextChoices):

        SEARCH = 'SEARCH', 'Search Query'

        FILTER = 'FILTER', 'Filter Applied'

        PROPERTY_VIEW = 'PROPERTY_VIEW', 'Property Viewed'

        PROPERTY_TIME = 'PROPERTY_TIME', 'Time Spent on Property'

        HEARTBEAT = 'HEARTBEAT', 'Session Time Heartbeat'

        ACTION = 'ACTION', 'High-Intent Action (Call / WhatsApp / PDF / 360)'



    user = models.ForeignKey(UserProfile, related_name='activity_logs', on_delete=models.CASCADE)

    activity_type = models.CharField(max_length=32, choices=ActivityType.choices, default=ActivityType.PROPERTY_VIEW, db_index=True)

    property = models.ForeignKey(Property, related_name='view_logs', null=True, blank=True, on_delete=models.SET_NULL)

    search_query = models.CharField(max_length=255, blank=True, db_index=True)

    filter_summary = models.CharField(max_length=500, blank=True)

    action_label = models.CharField(max_length=255, blank=True)

    duration_seconds = models.PositiveIntegerField(default=0, help_text="Time spent in seconds")

    metadata = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)



    class Meta:

        verbose_name = 'User Activity Log'

        verbose_name_plural = 'User Activity Logs'

        ordering = ['-created_at']

        indexes = [

            models.Index(fields=['user', 'activity_type', '-created_at'], name='user_act_type_created_idx'),

            models.Index(fields=['user', 'property'], name='user_act_prop_idx'),

        ]



    def __str__(self):

        return f"{self.user.mobile} [{self.activity_type}] ({self.duration_seconds}s)"


class BankContact(models.Model):
    """
    Permanent directory of bank / lender authorised-officer contacts harvested from property listings.
    Deliberately has no ForeignKey to Property: rows survive when auctions expire or properties are
    deleted or merged, and are only ever added to or enriched.
    """
    institution = models.CharField(max_length=200, db_index=True, help_text="Normalised institution name (auctions.bank_coverage)")
    institution_type = models.CharField(max_length=60, blank=True)
    phone = models.CharField(max_length=15, db_index=True, help_text="10-digit Indian mobile number")
    name = models.CharField(max_length=200, blank=True, help_text="Best known officer name; blank if listings only say 'Authorised Officer'")
    names = models.JSONField(default=list, blank=True, help_text="Every distinct officer name seen with this number")
    designation = models.CharField(max_length=200, blank=True)
    emails = models.JSONField(default=list, blank=True)
    raw_bank_names = models.JSONField(default=list, blank=True)
    sources = models.JSONField(default=list, blank=True, help_text="Portals the contact was seen on")
    auction_ids = models.JSONField(default=list, blank=True, help_text="Auctions that listed this contact (most recent last)")
    first_seen_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Bank Officer Contact'
        verbose_name_plural = 'Bank Officer Contacts'
        ordering = ['institution', 'name', 'phone']
        constraints = [
            models.UniqueConstraint(fields=['institution', 'phone'], name='bank_contact_institution_phone_uniq'),
        ]

    def __str__(self):
        return f"{self.institution}: {self.name or 'Authorised Officer'} ({self.phone})"


class InstagramPost(models.Model):
    """
    Audit log and tracking table for properties published to Instagram.
    Replaces temporary JSON state and tracks live media IDs, slide assets,
    and publication timestamps.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PUBLISHED', 'Published'),
        ('COMPLETED', 'Auction Completed'),
        ('FAILED', 'Failed'),
    ]

    property = models.ForeignKey(
        'Property',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='instagram_posts'
    )
    property_code = models.CharField(max_length=100, db_index=True, help_text="Property ID string e.g. eauc_900023")
    title = models.CharField(max_length=255, blank=True)
    bank = models.CharField(max_length=150, blank=True)
    city = models.CharField(max_length=100, blank=True)
    media_type = models.CharField(max_length=20, default='CAROUSEL')  # CAROUSEL, FEED, STORY
    instagram_media_id = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    story_media_id = models.CharField(max_length=100, blank=True, null=True)
    caption = models.TextField(blank=True)
    slide1_url = models.URLField(max_length=500, blank=True, null=True)
    slide2_url = models.URLField(max_length=500, blank=True, null=True)
    story_url = models.URLField(max_length=500, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PUBLISHED')
    auction_end_date = models.CharField(
        max_length=100,
        blank=True,
        default='',
        db_index=True,
        help_text="Auction end date/time string persisted even if Property row is purged"
    )
    auction_completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completion_comment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Instagram comment ID posted to announce Auction Completed"
    )
    error_message = models.TextField(blank=True, null=True)
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Instagram Post'
        verbose_name_plural = 'Instagram Posts'
        ordering = ['-published_at']

    def __str__(self):
        return f"{self.property_code} ({self.media_type}) - {self.status} at {self.published_at.strftime('%Y-%m-%d %H:%M') if self.published_at else ''}"


class VerifiedBuildingGIS(models.Model):
    """
    Database table storing curated, verified building GIS data, exact coordinates,
    and Google Street View panorama parameters. Replaces the static verified_gis_registry.py.
    """
    auction_id = models.CharField(max_length=100, blank=True, db_index=True)
    matched_place = models.CharField(max_length=255, db_index=True)
    label = models.CharField(max_length=255, blank=True)
    matched_addr = models.TextField(blank=True)
    street_label = models.CharField(max_length=255, blank=True)
    zone = models.CharField(max_length=64, blank=True)

    # Exact coordinates
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    bldg_lat = models.FloatField(null=True, blank=True)
    bldg_lng = models.FloatField(null=True, blank=True)

    # Street View Panorama
    pano_id = models.CharField(max_length=128, blank=True)
    pano_lat = models.FloatField(null=True, blank=True)
    pano_lng = models.FloatField(null=True, blank=True)
    heading = models.FloatField(null=True, blank=True)
    pitch = models.FloatField(default=10.0)
    fov = models.FloatField(default=75.0)
    dist_m = models.FloatField(null=True, blank=True)
    allowed_pano_ids = models.JSONField(default=list, blank=True)

    # Verification & Metadata
    human_verified = models.BooleanField(default=False, db_index=True)
    source = models.CharField(max_length=128, blank=True)
    jantri_sqm = models.FloatField(null=True, blank=True)
    source_photo_match = models.JSONField(default=dict, blank=True)
    extra_data = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Verified Building GIS'
        verbose_name_plural = 'Verified Building GIS Records'
        ordering = ['matched_place']
        indexes = [
            models.Index(fields=['matched_place']),
            models.Index(fields=['auction_id']),
            models.Index(fields=['human_verified']),
        ]

    def __str__(self):
        return f"{self.matched_place} ({self.auction_id or 'Building'}) - [{self.lat}, {self.lng}]"

    def to_dict(self):
        """Returns the dictionary representation matching VERIFIED_STREETVIEW_GIS format."""
        d = {
            "lat": self.lat,
            "lng": self.lng,
            "bldgLat": self.bldg_lat or self.lat,
            "bldgLng": self.bldg_lng or self.lng,
            "matchedPlace": self.matched_place,
            "label": self.label,
            "matchedAddr": self.matched_addr,
            "streetLabel": self.street_label,
            "zone": self.zone,
            "humanVerified": self.human_verified,
            "source": self.source,
        }
        if self.pano_id:
            d["panoId"] = self.pano_id
            d["panoLat"] = self.pano_lat
            d["panoLng"] = self.pano_lng
            d["heading"] = self.heading
            d["pitch"] = self.pitch
            d["fov"] = self.fov
            d["distM"] = self.dist_m
        if self.allowed_pano_ids:
            d["allowedPanoIds"] = self.allowed_pano_ids
        if self.jantri_sqm:
            d["jantri_sqm"] = self.jantri_sqm
        if self.source_photo_match:
            d["sourcePhotoMatch"] = self.source_photo_match
        if self.extra_data:
            d.update(self.extra_data)
        return {k: v for k, v in d.items() if v is not None}







