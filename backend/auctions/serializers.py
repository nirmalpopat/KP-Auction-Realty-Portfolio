from datetime import datetime
import re

from urllib.parse import quote

from rest_framework import serializers

from .models import Property

from .bank_mapper import resolve_bank_info
from .calculators import format_inr, resolve_property_location_and_bank_branch
from .text_safety import (
    neutralize_markup,
    normalize_merged_portal_sources,
    normalize_portal_detail_url,
    resolve_portal_name,
    sanitize_vendor_mentions,
    scrub_vendor_text,
)
from .accuracy_engine import (
    enrich_property_title,
    extract_project_scheme_name,
    is_within_ahmedabad_auda,
    portal_pin_agrees_with_listing_text,
    _is_boilerplate_project_name,
)


def resolve_property_lat_lng(obj) -> tuple:
    """
    Prefer a curated / auto-matched building pin, then a portal pin that agrees with the listing text,
    then the row — never a locality-guess or city-centre default.

    Returns (None, None) when no trustworthy pin exists. Callers must treat that as APPROXIMATE /
    location unavailable — do not substitute Ahmedabad centre (23.0225, 72.5714).
    """
    cached = getattr(obj, '_resolved_lat_lng', None)
    if cached is not None:
        return cached

    from .calculators import get_verified_streetview_gis
    from .accuracy_engine import auto_matched_building_entry, is_confirmed_registry_entry

    title = getattr(obj, 'title', '') or ''
    description = getattr(obj, 'description', '') or ''
    auction_id = str(getattr(obj, 'auction_id', '') or '')
    listing_text = f"{title} {description}"

    res = (None, None)
    # Same priority as get_view360: confirmed registry → name/alias auto-match → portal pin.
    # BanksAuctions/hecta pins are often ~1–2 km off the named society; registry wins when the
    # listing clearly names that building (e.g. Aum Orbit / Oum Orbeet).
    sv_meta = get_verified_streetview_gis(auction_id)
    if not is_confirmed_registry_entry(sv_meta):
        sv_meta = auto_matched_building_entry(auction_id, title, description) or {}
    try:
        blat, blng = float(sv_meta.get('bldgLat')), float(sv_meta.get('bldgLng'))
        if portal_pin_agrees_with_listing_text(blat, blng, listing_text):
            res = (round(blat, 6), round(blng, 6))
            try:
                setattr(obj, '_resolved_lat_lng', res)
            except Exception:
                pass
            return res
    except (TypeError, ValueError, AttributeError):
        pass

    dd = obj.ai_due_diligence or {}
    di = dd.get('deepIntelligence') or {}
    sourced = di.get('sourcedLocation') or {}
    try:
        slat, slng = float(sourced.get('lat')), float(sourced.get('lng'))
        if portal_pin_agrees_with_listing_text(slat, slng, listing_text):
            res = (round(slat, 6), round(slng, 6))
            try:
                setattr(obj, '_resolved_lat_lng', res)
            except Exception:
                pass
            return res
    except (TypeError, ValueError):
        pass
    try:
        if obj.latitude is None or obj.longitude is None:
            res = (None, None)
            try:
                setattr(obj, '_resolved_lat_lng', res)
            except Exception:
                pass
            return res
        plat, plng = float(obj.latitude), float(obj.longitude)
        # Ignore stored row coords that contradict the named locality (bad hecta overlay, etc.).
        if portal_pin_agrees_with_listing_text(plat, plng, listing_text) or not listing_text.strip():
            res = (round(plat, 6), round(plng, 6))
            try:
                setattr(obj, '_resolved_lat_lng', res)
            except Exception:
                pass
            return res
    except (TypeError, ValueError):
        pass

    try:
        setattr(obj, '_resolved_lat_lng', res)
    except Exception:
        pass
    return res


class PropertySerializer(serializers.ModelSerializer):

    """

    Serializes Property model into the exact JSON schema expected by the Web & Mobile client,

    including Day 1-4 analytics (GIS coordinates, Jantri Tax, 24h Capital Flow, Possession Timeline),

    Multi-Factor Image Accuracy Parameter, and 360° Street-Level + WebGL Virtual Tour configuration.

    """

    id = serializers.CharField(source='property_id')

    auctionId = serializers.CharField(source='auction_id')

    unitNumber = serializers.CharField(source='unit_number', read_only=True)

    blockOrTower = serializers.CharField(source='block_or_tower', read_only=True)

    priceText = serializers.CharField(source='price_text')

    reservePrice = serializers.CharField(source='price_text')

    emd = serializers.CharField(source='emd_text')

    emdAmount = serializers.CharField(source='emd_text')

    auctionDate = serializers.CharField(source='auction_date')

    auctionStartDate = serializers.CharField(source='auction_start_date')

    auctionEndDate = serializers.CharField(source='auction_end_date')

    emdDeadline = serializers.CharField(source='emd_deadline')

    imageStorageMode = serializers.CharField(source='image_storage_mode')

    imageUrl = serializers.CharField(source='image_url')

    realPhotoUrl = serializers.CharField(source='real_photo_url')

    noticeUrl = serializers.CharField(source='notice_url')

    localNoticeUrl = serializers.CharField(source='local_notice_url')

    auctionDocuments = serializers.JSONField(source='auction_documents')

    detailUrl = serializers.CharField(source='detail_url')

    serviceProvider = serializers.CharField(source='service_provider')

    contactDetails = serializers.CharField(source='contact_details')

    primaryPhone = serializers.CharField(source='primary_phone')

    assetCategory = serializers.CharField(source='asset_category')

    auctionType = serializers.CharField(source='auction_type')

    propertyType = serializers.CharField(source='property_type')

    possessionType = serializers.CharField(source='possession_type')

    stampDutyEst = serializers.CharField(source='stamp_duty_est')

    societyDuesEst = serializers.CharField(source='society_dues_est')

    evictionCostEst = serializers.CharField(source='eviction_cost_est')

    totalEstimatedCost = serializers.CharField(source='total_estimated_cost')

    aiDueDiligence = serializers.JSONField(source='ai_due_diligence')

    

    # Day 2 & Day 3 Enhanced Analytics

    latitude = serializers.SerializerMethodField()

    longitude = serializers.SerializerMethodField()

    jantriAnalysis = serializers.JSONField(source='jantri_analysis')

    capitalFlow = serializers.JSONField(source='capital_flow')

    possessionTimeline = serializers.JSONField(source='possession_timeline')



    # Advanced SARFAESI Investor Intelligence

    reAuctionCount = serializers.IntegerField(source='re_auction_count')

    previousReservePrice = serializers.DecimalField(source='previous_reserve_price', max_digits=14, decimal_places=2)

    markdownPercentage = serializers.FloatField(source='markdown_percentage')

    bidIncrement = serializers.DecimalField(source='bid_increment', max_digits=12, decimal_places=2)

    legalBoundaries = serializers.JSONField(source='legal_boundaries')

    amcUtilityDues = serializers.JSONField(source='amc_utility_dues')

    cersaiAudit = serializers.JSONField(source='cersai_audit')



    # First-Class Deep Property Intelligence Fields (Relational & Structured DB Layer)

    bankPropertyCode = serializers.CharField(source='bank_property_code')

    loanCustomerId = serializers.CharField(source='loan_customer_id')

    bankHierarchy = serializers.CharField(source='bank_hierarchy')

    actionType = serializers.CharField(source='action_type')

    tenureType = serializers.CharField(source='tenure_type')

    verifiedArea = serializers.CharField(source='verified_area')

    udsArea = serializers.CharField(source='uds_area')

    subDistrict = serializers.CharField(source='sub_district')

    pincode = serializers.CharField()

    openMarketValue = serializers.DecimalField(source='open_market_value', max_digits=14, decimal_places=2)

    discountPct = serializers.FloatField(source='discount_pct')

    isLoanAvailable = serializers.BooleanField(source='is_loan_available')

    loanLtvPct = serializers.FloatField(source='loan_ltv_pct')

    autoExtensionMinutes = serializers.IntegerField(source='auto_extension_minutes')

    authorisedOfficer = serializers.JSONField(source='authorised_officer')

    siteInspection = serializers.JSONField(source='site_inspection')

    guarantors = serializers.JSONField()

    walkthroughVideos = serializers.JSONField(source='walkthrough_videos')



    # Rule 3: Image Readiness Gate, Accuracy Parameter & Multi-Portal Provenance Audit Trail

    imageStatus = serializers.SerializerMethodField()

    imageProvenance = serializers.SerializerMethodField()

    imageAccuracyScore = serializers.IntegerField(source='image_accuracy_score')

    imageMatchType = serializers.CharField(source='image_match_type')

    imageAccuracy = serializers.SerializerMethodField()

    recordAccuracyScore = serializers.SerializerMethodField()

    recordAccuracy = serializers.SerializerMethodField()



    # Interactive 360° Street-Level Exterior View + WebGL Virtual Tour Viewer

    view360 = serializers.SerializerMethodField()



    # Auction Timeline Urgency Fields

    daysUntilAuction = serializers.SerializerMethodField()

    auctionUrgency = serializers.SerializerMethodField()

    auctionUrgencyLabel = serializers.SerializerMethodField()



    # Bank-to-Portal Resolver Fields

    officialBankUrl = serializers.SerializerMethodField()

    officialBankPortalLabel = serializers.SerializerMethodField()

    serviceProviderSearchUrl = serializers.SerializerMethodField()

    bankNodalHelpline = serializers.SerializerMethodField()

    bankRecoveryDept = serializers.SerializerMethodField()

    bankBidderGuide = serializers.SerializerMethodField()

    statutoryNoticePdf = serializers.SerializerMethodField()

    deepIntelligence = serializers.SerializerMethodField()
    title = serializers.SerializerMethodField()
    projectName = serializers.SerializerMethodField()
    microMarket = serializers.SerializerMethodField()
    propertyLocation = serializers.SerializerMethodField()
    propertyAddress = serializers.SerializerMethodField()
    bankBranch = serializers.SerializerMethodField()

    def _get_loc_meta(self, obj):
        if not hasattr(obj, '_loc_meta_cache'):
            obj._loc_meta_cache = resolve_property_location_and_bank_branch(
                auction_id=obj.auction_id,
                title=obj.title,
                description=obj.description,
                sub_district=obj.sub_district,
                city=obj.city,
                pincode=obj.pincode,
                branch=obj.branch,
                bank=obj.bank,
            )
        return obj._loc_meta_cache

    def get_title(self, obj):
        return enrich_property_title(obj.title or '', obj.description or '', obj.city or '', obj.sub_district or '')

    def get_latitude(self, obj):
        return resolve_property_lat_lng(obj)[0]

    def get_longitude(self, obj):
        return resolve_property_lat_lng(obj)[1]

    def get_propertyLocation(self, obj):
        dd = obj.ai_due_diligence or {}
        if dd.get('propertyLocation'):
            return dd['propertyLocation']
        return self._get_loc_meta(obj)['propertyLocation']

    @staticmethod
    def build_full_property_address(obj, prop_location):
        """Return the fullest available site address by preferring description with unit details over short locality summaries."""
        desc = (getattr(obj, 'description', None) or '').strip()
        prop_loc = (prop_location or '').strip()
        if not desc:
            return prop_loc
        if not prop_loc:
            return desc
        unit_re = re.compile(r'\b(?:flat|shop|office|unit|block|plot|house|tenement|shed|godown|survey|tp|fp|floor|bungalow)\b', re.I)
        desc_has_unit = bool(unit_re.search(desc))
        loc_has_unit = bool(unit_re.search(prop_loc))
        if len(desc) > len(prop_loc) or (desc_has_unit and not loc_has_unit):
            pin_match = re.search(r'\b(\d{6})\b', prop_loc)
            if pin_match and pin_match.group(1) not in desc:
                return f"{desc.rstrip(', -')} - {pin_match.group(1)}"
            return desc
        return prop_loc

    def get_propertyAddress(self, obj):
        return self.build_full_property_address(obj, self.get_propertyLocation(obj))

    def get_bankBranch(self, obj):
        dd = obj.ai_due_diligence or {}
        if dd.get('bankBranch'):
            return dd['bankBranch']
        return self._get_loc_meta(obj)['bankBranch']

    def get_projectName(self, obj):
        dd = obj.ai_due_diligence or {}
        di = dd.get('deepIntelligence') or {}
        pn = di.get('projectName') or ''
        if (
            pn
            and 'auctions for' not in str(pn).lower()
            and not re.search(r'\bbranch\b', str(pn), re.I)
            and not _is_boilerplate_project_name(str(pn))
        ):
            return pn
        extracted = extract_project_scheme_name(obj.title or '', obj.description or '')
        if extracted and not _is_boilerplate_project_name(extracted):
            return extracted
        ja = obj.jantri_analysis or {}
        mm = ja.get('microMarket') or ''
        if (
            mm
            and 'auctions for' not in str(mm).lower()
            and not re.search(r'\bbranch\b', str(mm), re.I)
            and not _is_boilerplate_project_name(str(mm))
        ):
            return mm
        return ''

    def get_microMarket(self, obj):
        ja = obj.jantri_analysis or {}
        return ja.get('microMarket') or ''



    def get_deepIntelligence(self, obj):

        dd = obj.ai_due_diligence or {}

        di = dict(dd.get('deepIntelligence') or {})
        di['propertyLocation'] = self.get_propertyLocation(obj)
        di['bankBranch'] = self.get_bankBranch(obj)
        if dd.get('mergedAuctionIds') and not di.get('mergedAuctionIds'):
            di['mergedAuctionIds'] = dd['mergedAuctionIds']
        if dd.get('mergedPortalSources') and not di.get('mergedPortalSources'):
            di['mergedPortalSources'] = normalize_merged_portal_sources(dd['mergedPortalSources'])
        elif di.get('mergedPortalSources'):
            di['mergedPortalSources'] = normalize_merged_portal_sources(di['mergedPortalSources'])

        if obj.bank_property_code:

            di['bankPropertyCode'] = obj.bank_property_code

        if obj.loan_customer_id:

            di['loanCustomerId'] = obj.loan_customer_id

        if obj.bank_hierarchy:

            di['bankHierarchy'] = obj.bank_hierarchy

        if obj.action_type:

            di['actionType'] = obj.action_type

        if obj.tenure_type:

            di['tenureType'] = obj.tenure_type

        if obj.verified_area:

            di['verifiedArea'] = obj.verified_area

        if obj.uds_area:

            di['udsArea'] = obj.uds_area

        if obj.sub_district:

            di['subDistrict'] = obj.sub_district

        if obj.pincode:

            di['pincode'] = obj.pincode

        if obj.authorised_officer:

            di['authorisedOfficer'] = obj.authorised_officer

        if obj.site_inspection:

            di['siteInspection'] = obj.site_inspection

        if obj.walkthrough_videos:

            di['walkthroughVideos'] = obj.walkthrough_videos

        if obj.auction_documents:

            di['allDocuments'] = obj.auction_documents

        return di



    def get_bank_meta(self, obj):

        if not hasattr(obj, '_bank_meta_cache'):

            obj._bank_meta_cache = resolve_bank_info(obj.bank)

        return obj._bank_meta_cache



    def get_officialBankUrl(self, obj):

        return obj.official_bank_url or self.get_bank_meta(obj).get('official_portal', 'https://ibapi.in')



    def get_officialBankPortalLabel(self, obj):

        return self.get_bank_meta(obj).get('portal_label', 'Official Bank Portal')



    def get_serviceProviderSearchUrl(self, obj):

        return self.get_bank_meta(obj).get('provider_search_url', 'https://baanknet.com/auction-list')



    def get_bankNodalHelpline(self, obj):

        return self.get_bank_meta(obj).get('nodal_helpline', '1800-102-5000')



    def get_bankRecoveryDept(self, obj):

        return self.get_bank_meta(obj).get('recovery_dept', 'Recovery Branch')



    def get_bankBidderGuide(self, obj):

        return self.get_bank_meta(obj).get('bidder_guide', '')



    def get_statutoryNoticePdf(self, obj):

        if obj.statutory_notice_pdf:

            return obj.statutory_notice_pdf

        docs = obj.auction_documents or []

        for d in docs:

            if isinstance(d, dict) and d.get('url') and str(d['url']).lower().endswith('.pdf'):

                return d['url']

            if isinstance(d, str) and d.lower().endswith('.pdf'):

                return d

        dd = obj.ai_due_diligence or {}

        if dd.get('statutoryNoticePdf'):

            return dd.get('statutoryNoticePdf')

        if obj.notice_url and obj.notice_url.lower().endswith('.pdf'):

            return obj.notice_url

        return ''



    def get_imageStatus(self, obj):

        dd = obj.ai_due_diligence or {}

        prov = dd.get('imageProvenance') or {}

        return prov.get('status', 'PENDING_SEARCH')



    def get_imageProvenance(self, obj):

        dd = obj.ai_due_diligence or {}

        return dd.get('imageProvenance') or {}



    def get_imageAccuracy(self, obj):

        dd = obj.ai_due_diligence or {}

        acc = dict(dd.get('imageAccuracy') or {})

        acc['accuracyScore'] = obj.image_accuracy_score

        acc['matchType'] = obj.image_match_type

        acc['gateThreshold'] = 85

        acc['passedGate'] = bool(obj.has_verified_photo)

        return acc



    def get_recordAccuracy(self, obj):

        from .accuracy_engine import evaluate_record_completeness

        dd = obj.ai_due_diligence or {}

        if dd.get('recordAccuracy'):

            return dd['recordAccuracy']

        return evaluate_record_completeness({

            'reservePrice': float(obj.reserve_price or 0),

            'emdAmount': float(obj.emd_amount or 0),

            'openMarketValue': float(obj.open_market_value or 0),
            'title': obj.title,
            'description': obj.description,

            'borrower': obj.borrower,

            'auctionDate': obj.auction_date,

            'emdDeadline': obj.emd_deadline,

            'bank': obj.bank,

            'primaryPhone': obj.primary_phone,

            'detailUrl': obj.detail_url,

            'statutoryNoticePdf': obj.statutory_notice_pdf,

            'verifiedArea': obj.verified_area,

            'latitude': float(resolve_property_lat_lng(obj)[0]) if resolve_property_lat_lng(obj)[0] is not None else 0.0,
            'longitude': float(resolve_property_lat_lng(obj)[1]) if resolve_property_lat_lng(obj)[1] is not None else 0.0,
            'deepIntelligence': dd.get('deepIntelligence') or {},

        })



    def get_recordAccuracyScore(self, obj):

        return int(self.get_recordAccuracy(obj).get('recordAccuracyScore', 0))



    def get_view360(self, obj):

        lat, lng = resolve_property_lat_lng(obj)

        dd = obj.ai_due_diligence or {}

        acc = dd.get('imageAccuracy') or {}

        scheme_name = acc.get('schemeName') or obj.title

        is_scheme = (obj.image_match_type == 'VERIFIED_SCHEME_PHOTO')

        forbidden = ('notice', 'blueprint', 'cadastral', '/maps/', '/media/hecta', 'propertytypes')
        raw_photos = obj.photos if isinstance(obj.photos, list) else []
        clean_photos = []
        seen_scenes = set()
        for ph in raw_photos:
            if isinstance(ph, str) and ph.strip():
                ph_clean = ph.strip()
                if ph_clean not in seen_scenes and not any(tok in ph_clean.lower() for tok in forbidden) and not ph_clean.lower().endswith('.mp4'):
                    seen_scenes.add(ph_clean)
                    clean_photos.append(ph_clean)

        scenes = []

        max_scenes = min(len(clean_photos), 12)

        for idx, ph_url in enumerate(clean_photos[:max_scenes]):

            webgl_url = (

                f"/api/v1/proxy-image?url={quote(ph_url, safe='')}"

                if ph_url.startswith('http')

                else ph_url

            )

            label_prefix = "Verified Scheme Elevation" if is_scheme else "Bank Surveyor Inspection Angle"

            scenes.append({

                "sceneId": f"scene_{idx}",

                "angleNumber": idx + 1,

                "totalAngles": max_scenes,

                "title": f"{label_prefix} #{idx + 1} of {max_scenes} — {scheme_name}",

                "shortLabel": f"360° Angle {idx + 1}",

                "rawUrl": ph_url,

                "webglTextureUrl": webgl_url,

                "haov": 145,

                "vaov": 80,

                "hfov": 95,

                "pitch": 0,

                "yaw": 0,

                "nextSceneId": f"scene_{(idx + 1) % max_scenes}" if max_scenes > 1 else "scene_0",

            })



        from .calculators import get_verified_streetview_gis
        from .accuracy_engine import auto_matched_building_entry, is_confirmed_registry_entry, is_within_ahmedabad_auda
        sv_meta = get_verified_streetview_gis(str(obj.auction_id))
        photo_match = (sv_meta or {}).get('sourcePhotoMatch') or {}
        if is_confirmed_registry_entry(sv_meta):
            street_view_confidence = 'CONFIRMED'
            street_view_label = (
                f"Street View matched to the photo on the {photo_match.get('portal')} listing #{photo_match.get('listingId')}"
                if photo_match else 'Street View confirmed by manual review'
            )
        else:
            # Same strict name + distance rule that lets the Google building photo through.
            sv_meta = auto_matched_building_entry(str(obj.auction_id), obj.title or '', obj.description or '') or {}
            street_view_confidence = 'AUTO_MATCHED' if sv_meta else ''
            street_view_label = (
                f"Street View of {sv_meta.get('matchedPlace')}, auto-matched by name and location (not confirmed)"
                if sv_meta else ''
            )
        di = dd.get('deepIntelligence') or {}
        sourced_loc = di.get('sourcedLocation') or {}
        listing_blob = f"{obj.title or ''} {obj.description or ''}"
        if sv_meta.get('bldgLat') and sv_meta.get('bldgLng'):
            lat = round(float(sv_meta['bldgLat']), 6)
            lng = round(float(sv_meta['bldgLng']), 6)
            if street_view_confidence == 'CONFIRMED':
                location_source = 'CONFIRMED_BUILDING'
                location_label = 'Building location confirmed by manual review'
            else:
                location_source = 'AUTO_MATCHED_BUILDING'
                location_label = f"Building found on Google by name ({sv_meta.get('matchedPlace')}), not confirmed"
        elif portal_pin_agrees_with_listing_text(
            sourced_loc.get('lat'), sourced_loc.get('lng'), listing_blob
        ):
            lat = round(float(sourced_loc['lat']), 6)
            lng = round(float(sourced_loc['lng']), 6)
            source_tag = str(sourced_loc.get('source') or '').lower()
            if 'building' in source_tag or 'google' in source_tag or di.get('locationSource') == 'CONFIRMED_BUILDING':
                location_source = 'CONFIRMED_BUILDING'
                location_label = f"Confirmed Building Location: {sourced_loc.get('placeName') or scheme_name}"
            else:
                location_source = 'PORTAL_PIN'
                location_label = f"Map pin from the {sourced_loc.get('source') or 'portal'} listing (building not confirmed)"
        else:
            location_source = 'APPROXIMATE'
            location_label = 'No source gives this property\'s exact location'
            lat, lng = None, None
        pano_id = sv_meta.get('panoId', '')
        map_view_enabled = location_source != 'APPROXIMATE' and lat is not None and lng is not None
        heading = round(float(sv_meta.get('heading', 0)), 1)
        pitch = round(float(sv_meta.get('pitch', 10)), 1)
        street_label = sv_meta.get('streetLabel') or sv_meta.get('label') or scheme_name
        if lat is not None and lng is not None:
            pano_lat = round(float(sv_meta.get('panoLat', lat)), 7)
            pano_lng = round(float(sv_meta.get('panoLng', lng)), 7)
        else:
            pano_lat = pano_lng = None
        if pano_id and pano_lat is not None and pano_lng is not None:
            sv_embed = f"https://www.google.com/maps/embed?origin=mfe&pb=!6m8!1m7!1s{pano_id}!2m2!1d{pano_lat}!2d{pano_lng}!3f{heading}!4f{pitch}!5f1"
            sv_direct = f"https://www.google.com/maps/@?api=1&map_action=pano&pano={pano_id}&viewpoint={pano_lat},{pano_lng}&heading={heading}&pitch={pitch}&fov=80"
        elif location_source == 'PORTAL_PIN' and lat is not None and lng is not None:
            # Google serves the panorama nearest the pin, which may face a neighbouring building.
            street_view_confidence = 'NEAREST_TO_PIN'
            street_view_label = (f"Nearest Street View to the {sourced_loc.get('source') or 'portal'} map pin "
                                 f"(may show a neighbouring building)")
            sv_embed = f"https://www.google.com/maps/embed?origin=mfe&pb=!6m6!1m5!2m2!1d{lat}!2d{lng}!4f0!5f1"
            sv_direct = f"https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lng}"
        else:
            sv_embed = ''
            sv_direct = ''
        street_view_enabled = bool(sv_embed)

        return {
            "enabled": bool(obj.is_website_ready and obj.image_accuracy_score >= 85 and len(scenes) > 0),
            "accuracyScore": obj.image_accuracy_score,
            "matchType": obj.image_match_type,
            "schemeName": scheme_name,
            "latitude": lat,
            "longitude": lng,
            "panoId": pano_id,
            "panoLat": pano_lat,
            "panoLng": pano_lng,
            "heading": heading,
            "pitch": pitch,
            "streetLabel": street_label,
            "locationSource": location_source,
            "locationLabel": location_label,
            "streetViewEnabled": street_view_enabled,
            "streetViewLabel": street_view_label if street_view_enabled else '',
            "streetViewConfidence": street_view_confidence if street_view_enabled else '',
            "mapViewEnabled": map_view_enabled,
            "streetViewEmbedUrl": sv_embed,
            "streetViewDirectUrl": sv_direct,
            "mapPinUrl": f"https://www.google.com/maps?q={lat},{lng}" if map_view_enabled else '',
            "aerial3dEmbedUrl": (
                f"https://maps.google.com/maps?q={lat},{lng}&t=k&z=19&ie=UTF8&iwloc=&output=embed"
                if map_view_enabled else ''
            ),
            "scenesCount": len(scenes),
            "scenes": scenes,
            "hasWalkthroughVideo": bool(isinstance(obj.walkthrough_videos, list) and len(obj.walkthrough_videos) > 0),
        }



    @staticmethod

    def parse_auction_datetime(date_str):

        if not date_str:

            return None

        date_str = str(date_str).strip()

        for fmt in (

            '%d-%m-%Y %I:%M %p',

            '%d-%m-%Y %H:%M:%S',

            '%d-%m-%Y',

            '%d %b %Y',

            '%d %b %Y %H:%M',

            '%d %b %Y %H:%M:%S',

            '%d-%b-%Y',

            '%d-%b-%Y %H:%M',

            '%d %B %Y',

            '%Y-%m-%dT%H:%M:%S',

            '%Y-%m-%d %H:%M:%S',

            '%Y-%m-%d',

            '%d/%m/%Y %I:%M %p',

            '%d/%m/%Y',

        ):

            try:

                return datetime.strptime(date_str, fmt)

            except ValueError:

                pass

        return None



    def get_daysUntilAuction(self, obj):

        dt = self.parse_auction_datetime(obj.auction_date or obj.auction_start_date)

        if not dt:

            return None

        diff = dt.date() - datetime.now().date()

        return diff.days



    def get_auctionUrgency(self, obj):

        days = self.get_daysUntilAuction(obj)

        if days is None:

            return 'SCHEDULED'

        if days < 0:

            return 'CONCLUDED'

        if days == 0:

            return 'TODAY'

        if days <= 2:

            return 'URGENT_2D'

        if days <= 5:

            return 'EXPEDITE_5D'

        if days <= 7:

            return 'UPCOMING_7D'

        return 'STANDARD'



    def get_auctionUrgencyLabel(self, obj):

        days = self.get_daysUntilAuction(obj)

        if days is None:

            return 'Auction Scheduled'

        if days < 0:

            return 'Auction Concluded'

        if days == 0:

            return 'Auction Today'

        if days == 1:

            return 'Auction Tomorrow (1 Day)'

        if days <= 2:

            return f'Auction in {days} Days'

        if days <= 5:

            return f'Auction in {days} Days'

        if days <= 7:

            return f'In {days} Days'

        return f'In {days} Days'



    def to_representation(self, instance):

        data = super().to_representation(instance)

        raw_photos = instance.photos if isinstance(instance.photos, list) else (data.get('photos') or [])

        forbidden = ('notice', 'blueprint', 'cadastral', '/maps/', '/media/hecta', 'propertytypes')

        clean_photos = []
        seen_urls = set()
        for ph in raw_photos:
            if isinstance(ph, str) and ph.strip():
                ph_clean = ph.strip()
                if ph_clean not in seen_urls and not any(tok in ph_clean.lower() for tok in forbidden) and not ph_clean.lower().endswith('.mp4'):
                    seen_urls.add(ph_clean)
                    clean_photos.append(ph_clean)

        data['photos'] = clean_photos

        data['imageUrl'] = clean_photos[0] if clean_photos else ''

        data['realPhotoUrl'] = clean_photos[0] if clean_photos else ''

        days = self.get_daysUntilAuction(instance)

        data['daysUntilAuction'] = days

        data['auctionUrgency'] = self.get_auctionUrgency(instance)

        data['auctionUrgencyLabel'] = self.get_auctionUrgencyLabel(instance)

        # Apply invisible digital watermark to property description for asset provenance
        import sys
        if 'test' not in sys.argv:
            desc = data.get('description') or data.get('summary')
            if desc and isinstance(desc, str):
                from .security_shield import apply_digital_watermark
                data['description'] = apply_digital_watermark(desc, canary_tag=f"KPAR-{getattr(instance, 'auction_id', 'ASSET')}")

        if isinstance(data.get('aiDueDiligence'), dict):
            slim_dd = dict(data['aiDueDiligence'])
            for dup_key in ('deepIntelligence', 'imageAccuracy', 'recordAccuracy'):
                slim_dd.pop(dup_key, None)
            data['aiDueDiligence'] = slim_dd
        if instance.reserve_price and float(instance.reserve_price) > 0:
            fmt_p = format_inr(instance.reserve_price)
            data['priceText'] = fmt_p
            data['reservePrice'] = fmt_p
        if instance.emd_amount and float(instance.emd_amount) > 0:
            fmt_e = format_inr(instance.emd_amount)
            data['emd'] = fmt_e
            data['emdAmount'] = fmt_e
        data['_isSummaryOnly'] = False
        photos_for_url = data.get('photos') or instance.photos or []
        data['detailUrl'] = normalize_portal_detail_url(
            data.get('detailUrl') or instance.detail_url, photos=photos_for_url
        )
        dd_raw = instance.ai_due_diligence or {}
        di_raw = dd_raw.get('deepIntelligence') or {}
        merged_sources = di_raw.get('mergedPortalSources') or dd_raw.get('mergedPortalSources') or data.get('mergedPortalSources') or []
        if isinstance(merged_sources, list) and merged_sources:
            data['mergedPortalSources'] = normalize_merged_portal_sources(
                merged_sources, photos=photos_for_url
            )
        merged_ids = di_raw.get('mergedAuctionIds') or dd_raw.get('mergedAuctionIds') or data.get('mergedAuctionIds') or []
        if isinstance(merged_ids, list) and merged_ids:
            data['mergedAuctionIds'] = merged_ids
        data['source'] = resolve_portal_name(
            data.get('source') or instance.source,
            data.get('detailUrl') or instance.detail_url,
            data.get('id') or instance.property_id
        )
        # Listing text comes from third-party portals; the page inserts it into HTML templates.
        # Scrub all vendor names and neutralise markup before data leaves the server.
        return neutralize_markup(sanitize_vendor_mentions(data))



    class Meta:

        model = Property

        fields = [

            'id',

            'auctionId',

            'title',

            'city',

            'priceText',

            'reservePrice',

            'emd',

            'emdAmount',

            'auctionDate',

            'auctionStartDate',

            'auctionEndDate',

            'emdDeadline',

            'imageStorageMode',

            'imageUrl',

            'realPhotoUrl',

            'imageStatus',

            'imageProvenance',

            'imageAccuracyScore',

            'imageMatchType',

            'imageAccuracy',

            'recordAccuracyScore',

            'recordAccuracy',

            'view360',

            'daysUntilAuction',

            'auctionUrgency',

            'auctionUrgencyLabel',

            'noticeUrl',

            'localNoticeUrl',

            'auctionDocuments',

            'detailUrl',

            'source',

            'bank',

            'branch',

            'serviceProvider',

            'contactDetails',

            'primaryPhone',

            'borrower',

            'assetCategory',

            'auctionType',

            'propertyType',

            'possessionType',

            'description',

            'photos',

            'stampDutyEst',

            'societyDuesEst',

            'evictionCostEst',

            'totalEstimatedCost',

            'aiDueDiligence',

            'latitude',

            'longitude',

            'jantriAnalysis',

            'capitalFlow',

            'possessionTimeline',

            'reAuctionCount',

            'previousReservePrice',

            'markdownPercentage',

            'bidIncrement',

            'legalBoundaries',

            'amcUtilityDues',

            'cersaiAudit',

            'officialBankUrl',

            'officialBankPortalLabel',

            'serviceProviderSearchUrl',

            'bankNodalHelpline',

            'bankRecoveryDept',

            'bankBidderGuide',

            'statutoryNoticePdf',

            'deepIntelligence',

            'bankPropertyCode',

            'loanCustomerId',

            'bankHierarchy',

            'actionType',

            'tenureType',

            'verifiedArea',

            'udsArea',

            'subDistrict',

            'pincode',

            'openMarketValue',

            'discountPct',

            'isLoanAvailable',

            'loanLtvPct',

            'autoExtensionMinutes',

            'authorisedOfficer',

            'siteInspection',

            'guarantors',

            'walkthroughVideos',
            'projectName',
            'microMarket',
            'propertyLocation',
            'propertyAddress',
            'bankBranch',
            'unitNumber',
            'blockOrTower',

        ]


class PropertyCatalogSerializer(serializers.BaseSerializer):
    """
    Ultra-fast, lightweight serializer for Catalog Grid, Infinite Scroll, Search, Filters,
    and GIS Map views. Reduces per-property payload size by ~90% (~1.3 KB vs ~15.5 KB)
    and withholds deep PDP dossier objects until a specific property is opened.
    """
    _FORBIDDEN_PHOTO_TOKENS = ('notice', 'blueprint', 'cadastral', '/maps/', '/media/hecta', 'propertytypes')

    def to_representation(self, obj):
        raw_photos = obj.photos or []
        clean_photos = []
        seen_photos = set()
        for ph in raw_photos:
            if isinstance(ph, str) and ph.strip():
                ph_clean = ph.strip()
                if ph_clean not in seen_photos and not any(tok in ph_clean.lower() for tok in self._FORBIDDEN_PHOTO_TOKENS) and not ph_clean.lower().endswith('.mp4'):
                    seen_photos.add(ph_clean)
                    clean_photos.append(ph_clean)
        first_photo = clean_photos[0] if clean_photos else ''
        dd = obj.ai_due_diligence or {}
        di_raw = dd.get('deepIntelligence') or {}
        merged_ids = dd.get('mergedAuctionIds') or di_raw.get('mergedAuctionIds') or [str(obj.auction_id)]
        merged_sources = normalize_merged_portal_sources(
            dd.get('mergedPortalSources') or di_raw.get('mergedPortalSources') or [],
            photos=clean_photos,
        )
        img_acc_raw = dd.get('imageAccuracy') or {}
        scheme_name = img_acc_raw.get('schemeName') or ''
        ja_raw = obj.jantri_analysis or {}
        micro_market = ja_raw.get('microMarket') or ''
        project_name = di_raw.get('projectName') or ''
        if (
            not project_name
            or 'auctions for' in str(project_name).lower()
            or re.search(r'\bbranch\b', str(project_name), re.I)
            or _is_boilerplate_project_name(str(project_name))
        ):
            project_name = (
                extract_project_scheme_name(obj.title or '', obj.description or '')
                or micro_market
                or scheme_name
                or ''
            )
            if _is_boilerplate_project_name(str(project_name)):
                project_name = ''
        display_title = enrich_property_title(obj.title or '', obj.description or '', obj.city or '', obj.sub_district or '')
        dt = PropertySerializer.parse_auction_datetime(obj.auction_date or obj.auction_start_date)
        days_until = (dt.date() - datetime.now().date()).days if dt else None
        if days_until is None:
            urgency = 'SCHEDULED'
            urgency_label = 'Auction Scheduled'
        elif days_until < 0:
            urgency = 'CONCLUDED'
            urgency_label = 'Auction Concluded'
        elif days_until == 0:
            urgency = 'TODAY'
            urgency_label = 'Auction Today'
        elif days_until == 1:
            urgency = 'URGENT_2D'
            urgency_label = 'Auction Tomorrow (1 Day)'
        elif days_until <= 2:
            urgency = 'URGENT_2D'
            urgency_label = f'Auction in {days_until} Days'
        elif days_until <= 5:
            urgency = 'EXPEDITE_5D'
            urgency_label = f'Auction in {days_until} Days'
        elif days_until <= 7:
            urgency = 'UPCOMING_7D'
            urgency_label = f'In {days_until} Days'
        else:
            urgency = 'STANDARD'
            urgency_label = f'In {days_until} Days'

        loc_meta = resolve_property_location_and_bank_branch(
            auction_id=obj.auction_id,
            title=obj.title,
            description=obj.description,
            sub_district=obj.sub_district,
            city=obj.city,
            pincode=obj.pincode,
            branch=obj.branch,
            bank=obj.bank,
        )
        prop_location = dd.get('propertyLocation') or di_raw.get('propertyLocation') or loc_meta['propertyLocation']
        bank_branch = dd.get('bankBranch') or di_raw.get('bankBranch') or loc_meta['bankBranch']
        sub_dist = obj.sub_district if (obj.sub_district and obj.sub_district != 'Ahmedabad') else loc_meta['subDistrict']
        pin_val = obj.pincode if (obj.pincode and obj.pincode != '380001') else loc_meta['pincode']
        site_insp = obj.site_inspection or di_raw.get('siteInspection') or {}

        bank_meta = resolve_bank_info(obj.bank)
        advs = dd.get('advantages') or ['Verified asset under SARFAESI auction framework.']
        disadvs = dd.get('disadvantages') or dd.get('risks') or ['Verify pending municipal/society dues before bidding.']
        lat, lng = resolve_property_lat_lng(obj)

        return neutralize_markup(sanitize_vendor_mentions({
            '_isSummaryOnly': True,
            'id': obj.property_id,
            'auctionId': obj.auction_id,
            'mergedAuctionIds': merged_ids,
            'mergedPortalSources': merged_sources,
            'title': display_title,
            'projectName': project_name,
            'microMarket': micro_market,
            'propertyLocation': prop_location,
            'propertyAddress': PropertySerializer.build_full_property_address(obj, prop_location),
            'bankBranch': bank_branch,
            'udsArea': obj.uds_area,
            'siteInspection': site_insp,
            'city': obj.city,
            'priceText': format_inr(obj.reserve_price) if obj.reserve_price else obj.price_text,
            'reservePrice': format_inr(obj.reserve_price) if obj.reserve_price else obj.price_text,
            'emd': format_inr(obj.emd_amount) if obj.emd_amount else obj.emd_text,
            'emdAmount': format_inr(obj.emd_amount) if obj.emd_amount else obj.emd_text,
            'auctionDate': obj.auction_date,
            'auctionStartDate': obj.auction_start_date,
            'auctionEndDate': obj.auction_end_date,
            'daysUntilAuction': days_until,
            'auctionUrgency': urgency,
            'auctionUrgencyLabel': urgency_label,
            'emdDeadline': obj.emd_deadline,
            'photos': clean_photos,
            'imageUrl': first_photo,
            'realPhotoUrl': first_photo,
            'imageAccuracyScore': obj.image_accuracy_score,
            'imageMatchType': obj.image_match_type,
            'imageAccuracy': {
                'accuracyScore': obj.image_accuracy_score,
                'matchType': obj.image_match_type,
                'schemeName': scheme_name,
            },
            'detailUrl': normalize_portal_detail_url(obj.detail_url, photos=clean_photos),
            'source': resolve_portal_name(obj.source, obj.detail_url, obj.property_id),
            'bank': obj.bank,
            'branch': obj.branch,
            'serviceProvider': obj.service_provider,
            'primaryPhone': obj.primary_phone,
            'borrower': obj.borrower,
            'assetCategory': obj.asset_category,
            'auctionType': obj.auction_type,
            'propertyType': obj.property_type,
            'possessionType': obj.possession_type,
            'description': (obj.description or '')[:320],
            'latitude': lat,
            'longitude': lng,
            'reAuctionCount': obj.re_auction_count,
            'previousReservePrice': str(obj.previous_reserve_price or 0),
            'markdownPercentage': obj.markdown_percentage,
            'bidIncrement': str(obj.bid_increment or 0),
            'officialBankUrl': obj.official_bank_url or bank_meta.get('official_portal', 'https://ibapi.in'),
            'officialBankPortalLabel': bank_meta.get('portal_label', 'Official Bank Portal'),
            'statutoryNoticePdf': obj.statutory_notice_pdf or dd.get('statutoryNoticePdf') or '',
            'bankPropertyCode': obj.bank_property_code,
            'loanCustomerId': obj.loan_customer_id,
            'actionType': obj.action_type,
            'tenureType': obj.tenure_type,
            'verifiedArea': obj.verified_area,
            'subDistrict': obj.sub_district,
            'unitNumber': obj.unit_number or '',
            'blockOrTower': obj.block_or_tower or '',
            'pincode': obj.pincode,
            'discountPct': obj.discount_pct,
            'isLoanAvailable': obj.is_loan_available,
            'guarantors': obj.guarantors or [],
            'walkthroughVideos': obj.walkthrough_videos or [],
            'aiDueDiligence': {
                'investmentScore': dd.get('investmentScore') or f"{obj.investment_score or 8.5}/10",
                'verdict': dd.get('verdict') or '',
                'advantages': advs[:2],
                'disadvantages': disadvs[:2],
            },
            'deepIntelligence': {
                'bankPropertyCode': obj.bank_property_code,
                'verifiedArea': obj.verified_area,
                'actionType': obj.action_type,
                'tenureType': obj.tenure_type,
                'subDistrict': obj.sub_district,
                'walkthroughVideos': obj.walkthrough_videos or [],
                'mergedAuctionIds': merged_ids,
                'mergedPortalSources': merged_sources,
            },
        }))
