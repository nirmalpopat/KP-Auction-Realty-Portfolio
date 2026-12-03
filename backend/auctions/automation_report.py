"""
Admin "Automation Results" report: per-portal health and volumes of the daily scraping job,
built from the scraper audit log (`auctions_scraper_audit_run`) plus live catalog counts.
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from django.db.models import Count, Q
from django.utils import timezone

from .daily_scraper import get_recent_scraper_runs
from .models import Property

# key = sourceStats key written by DailyScraperService.run_all; source_arg = --source value;
# labels = Property.source values that portal has written (older runs used different labels).
PORTALS: List[Dict[str, Any]] = [
    {'key': 'baanknet.com', 'source_arg': 'baanknet', 'name': 'Baanknet (PSB Alliance)',
     'url': 'https://baanknet.com', 'labels': ('baanknet.com', 'Baanknet (PSB Alliance)')},
    {'key': 'bankeauctions.com', 'source_arg': 'bankeauctions', 'name': 'BankEAuctions (C1 India)',
     'url': 'https://www.bankeauctions.com', 'labels': ('bankeauctions.com',)},
    {'key': 'banksauctions.com', 'source_arg': 'banksauctions', 'name': 'BanksAuctions',
     'url': 'https://banksauctions.com', 'labels': ('banksauctions.com',)},
    {'key': 'foreclosureindia.com', 'source_arg': 'foreclosureindia', 'name': 'ForeclosureIndia',
     'url': 'https://foreclosureindia.com', 'labels': ('foreclosureindia.com',)},
    {'key': 'findauction.in', 'source_arg': 'findauction', 'name': 'FindAuction',
     'url': 'https://findauction.in', 'labels': ('FindAuction.in', 'findauction.in')},
    {'key': 'eauctionsindia.com', 'source_arg': 'eauctionsindia', 'name': 'eAuctionsIndia',
     'url': 'https://www.eauctionsindia.com', 'labels': ('eAuctionsIndia', 'eauctionsindia.com')},
    {'key': 'hecta.co', 'source_arg': 'hecta', 'name': 'Hecta (Multi-Bank SARFAESI)',
     'url': 'https://hecta.co', 'labels': ('Hecta / Multi-Bank SARFAESI', 'hecta.co')},
    {'key': 'bankauctiondeals.com', 'source_arg': 'bankauctiondeals', 'name': 'Bank Auction Deals',
     'url': 'https://bankauctiondeals.com', 'labels': ('BankAuctionDeals',)},
    {'key': 'auctiontiger.in', 'source_arg': 'auctiontiger', 'name': 'AuctionTiger',
     'url': 'https://www.auctiontiger.in', 'labels': ('AuctionTiger',)},
    {'key': 'bidbazaar.co', 'source_arg': 'bidbazaar', 'name': 'BidBazaar',
     'url': 'https://bidbazaar.co', 'labels': ('BidBazaar',)},
    {'key': 'xpertauction.com', 'source_arg': 'xpertauction', 'name': 'XpertAuction (XpertARC)',
     'url': 'https://www.xpertauction.com', 'labels': ('XpertAuction',)},
    {'key': 'bidassist.com', 'source_arg': 'bidassist', 'name': 'BidAssist',
     'url': 'https://bidassist.com', 'labels': ('BidAssist', 'bidassist.com')},
    {'key': 'eauctioninfo.com', 'source_arg': 'eauctioninfo', 'name': 'eAuctionInfo',
     'url': 'https://www.eauctioninfo.com', 'labels': ('eAuctionInfo', 'eauctioninfo.com')},
]

DAILY_JOB_HOUR = 6
HISTORY_POINTS = 10
WINDOW_DAYS = 7
MISSING_PHOTO_LIST_LIMIT = 300

UNIT_PHOTO = 'BANK_SURVEYOR_PHOTO'
SCHEME_PHOTO = 'VERIFIED_SCHEME_PHOTO'
AUTO_BUILDING_PHOTO = 'GOOGLE_BUILDING_PHOTO'


def _has_display_photo_q() -> Q:
    """Properties that render a real photo (bank surveyor, verified scheme, or verified Street View / aerial satellite)."""
    return Q(has_verified_photo=True) | (~Q(image_url='') & Q(image_match_type=AUTO_BUILDING_PHOTO))


def _portal_for_label(label: str) -> Optional[Dict[str, Any]]:
    return next((p for p in PORTALS if label in p['labels']), None)


def _photo_coverage(source_labels=None) -> Dict[str, int]:
    """Unit photo (bank surveyor), building/scheme/aerial photo only, or no photo at all."""
    qs = Property.objects.all()
    if source_labels is not None:
        qs = qs.filter(source__in=source_labels)
    with_photo = qs.filter(_has_display_photo_q())
    no_photo = qs.exclude(_has_display_photo_q()).count()
    unit_count = qs.filter(has_verified_photo=True, image_match_type=UNIT_PHOTO).count()
    return {
        'unitPhoto': unit_count,
        'buildingPhotoOnly': max(0, with_photo.count() - unit_count),
        'noPhoto': no_photo,
    }


def _properties_without_photo(limit: int) -> List[Dict[str, Any]]:
    rows = (
        Property.objects.exclude(_has_display_photo_q())
        .order_by('-created_at')
        .values('auction_id', 'property_id', 'title', 'source', 'bank', 'city', 'auction_date',
                'detail_url', 'image_match_type', 'created_at')[:limit]
    )
    result = []
    for r in rows:
        portal = _portal_for_label(r['source'])
        result.append({
            'auctionId': r['auction_id'],
            'propertyId': r['property_id'],
            'title': r['title'],
            'source': r['source'],
            'portalKey': portal['key'] if portal else None,
            'portalName': portal['name'] if portal else (r['source'] or 'Unknown'),
            'bank': r['bank'],
            'city': r['city'],
            'auctionDate': r['auction_date'],
            'detailUrl': r['detail_url'],
            'imageMatchType': r['image_match_type'],
            'addedAt': r['created_at'].isoformat() if r['created_at'] else None,
        })
    return result


def _parse_ts(value: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def _run_covers(run: Dict[str, Any], portal: Dict[str, Any]) -> bool:
    return run.get('source') in ('all', portal['source_arg'])


def _portal_error(run: Dict[str, Any], portal: Dict[str, Any]) -> str:
    return next((e for e in run.get('errors') or [] if str(e).startswith(portal['key'])), '')


def _next_daily_run(now: datetime) -> datetime:
    nxt = now.replace(hour=DAILY_JOB_HOUR, minute=0, second=0, microsecond=0)
    return nxt if nxt > now else nxt + timedelta(days=1)


def _summarise_run(run: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'runId': run.get('runId'),
        'timestamp': run.get('timestamp'),
        'source': run.get('source'),
        'dryRun': bool(run.get('dryRun')),
        'maxPerSource': run.get('maxPerSource'),
        'status': run.get('status'),
        'scanned': run.get('scannedCount', 0),
        'netNew': run.get('netNewProperties', 0),
        'enriched': run.get('enrichedProperties', 0),
        'duplicatesMerged': run.get('duplicatesMerged') or 0,
        'durationSeconds': run.get('durationSeconds', 0),
        'finalTotal': run.get('finalTotal'),
        'errors': run.get('errors') or [],
        'sourceStats': run.get('sourceStats') or {},
        'verificationReport': run.get('verificationReport'),
    }


def _portal_report(portal, runs, counts, ready_counts, added_recent, window_start) -> Dict[str, Any]:
    covering = [r for r in runs if _run_covers(r, portal)]
    # Runs recorded before per-source stats existed cannot be attributed to a single portal.
    attributable = [r for r in covering if portal['key'] in (r.get('sourceStats') or {}) or _portal_error(r, portal)]
    live = [r for r in attributable if not r.get('dryRun')]

    last = attributable[0] if attributable else None
    last_stats = (last.get('sourceStats') or {}).get(portal['key']) if last else None
    last_error = _portal_error(last, portal) if last else ''
    if last is None:
        health = 'UNTRACKED' if covering else 'NEVER_RUN'
    elif last_error:
        health = 'ERROR'
    elif not last_stats or not last_stats.get('scanned'):
        health = 'ZERO_LISTINGS'
    else:
        health = 'OK'

    last_ok = next(
        (r for r in attributable if ((r.get('sourceStats') or {}).get(portal['key']) or {}).get('scanned')),
        None,
    )
    recent = [r for r in live if (_parse_ts(r.get('timestamp')) or datetime.min) >= window_start]
    recent_stats = [(r.get('sourceStats') or {}).get(portal['key']) or {} for r in recent]

    return {
        'key': portal['key'],
        'name': portal['name'],
        'url': portal['url'],
        'sourceArg': portal['source_arg'],
        'health': health,
        'catalogCount': sum(counts.get(label, 0) for label in portal['labels']),
        'websiteReadyCount': sum(ready_counts.get(label, 0) for label in portal['labels']),
        'addedLastWindow': sum(added_recent.get(label, 0) for label in portal['labels']),
        'photoCoverage': _photo_coverage(portal['labels']),
        'lastRun': {
            'runId': last.get('runId'),
            'timestamp': last.get('timestamp'),
            'dryRun': bool(last.get('dryRun')),
            'scanned': (last_stats or {}).get('scanned', 0),
            'netNew': (last_stats or {}).get('netNew', 0),
            'enriched': (last_stats or {}).get('enriched', 0),
            'error': last_error,
        } if last else None,
        'lastSuccessfulScrapeAt': last_ok.get('timestamp') if last_ok else None,
        'lastIncludedInRunAt': covering[0].get('timestamp') if covering else None,
        'window': {
            'runs': len(recent),
            'scanned': sum(s.get('scanned', 0) for s in recent_stats),
            'netNew': sum(s.get('netNew', 0) for s in recent_stats),
            'enriched': sum(s.get('enriched', 0) for s in recent_stats),
            'errors': sum(1 for r in recent if _portal_error(r, portal)),
        },
        'history': [
            {
                'timestamp': r.get('timestamp'),
                'dryRun': bool(r.get('dryRun')),
                **{k: ((r.get('sourceStats') or {}).get(portal['key']) or {}).get(k, 0) for k in ('scanned', 'netNew', 'enriched')},
                'error': bool(_portal_error(r, portal)),
            }
            for r in reversed(attributable[:HISTORY_POINTS])
        ],
    }


def build_automation_report(run_limit: int = 50) -> Dict[str, Any]:
    from .views import get_website_ready_queryset

    now = datetime.now()
    window_start = now - timedelta(days=WINDOW_DAYS)
    runs = get_recent_scraper_runs(limit=run_limit)

    def per_source(qs):
        return dict(qs.order_by().values_list('source').annotate(n=Count('id')))

    counts = per_source(Property.objects.all())
    ready_counts = per_source(get_website_ready_queryset())
    # Audit timestamps are naive local time; Property.created_at is timezone-aware.
    added_recent = per_source(Property.objects.filter(created_at__gte=timezone.now() - timedelta(days=WINDOW_DAYS)))

    portals = [_portal_report(p, runs, counts, ready_counts, added_recent, window_start) for p in PORTALS]
    known_labels = {label for p in PORTALS for label in p['labels']}
    other_sources = sorted(
        ({'source': label or 'Unknown', 'count': n} for label, n in counts.items() if label not in known_labels),
        key=lambda s: -s['count'],
    )

    photo_coverage = _photo_coverage()
    missing_photos = _properties_without_photo(MISSING_PHOTO_LIST_LIMIT)

    live_runs = [r for r in runs if not r.get('dryRun')]
    recent_runs = [r for r in live_runs if (_parse_ts(r.get('timestamp')) or datetime.min) >= window_start]
    last = runs[0] if runs else None

    return {
        'success': True,
        'generatedAt': now.isoformat(),
        'windowDays': WINDOW_DAYS,
        'schedule': {
            'dailyJob': f'Daily at {DAILY_JOB_HOUR:02d}:00 IST (all portals)',
            'nextScheduledRun': _next_daily_run(now).isoformat(),
            'liveSourceCheck': 'Daily at 07:00 IST in CI (one live property per portal)',
        },
        'summary': {
            'totalRunsRecorded': len(runs),
            'lastRunAt': last.get('timestamp') if last else None,
            'lastRunStatus': last.get('status') if last else None,
            'lastRunSource': last.get('source') if last else None,
            'runsInWindow': len(recent_runs),
            'warningRunsInWindow': sum(1 for r in recent_runs if r.get('status') != 'SUCCESS'),
            'netNewInWindow': sum(r.get('netNewProperties', 0) for r in recent_runs),
            'enrichedInWindow': sum(r.get('enrichedProperties', 0) for r in recent_runs),
            'duplicatesMergedInWindow': sum(r.get('duplicatesMerged') or 0 for r in recent_runs),
            'catalogTotal': sum(counts.values()),
            'websiteReadyTotal': sum(ready_counts.values()),
            'portalsHealthy': sum(1 for p in portals if p['health'] == 'OK'),
            'portalsTotal': len(portals),
            'photoCoverage': photo_coverage,
        },
        'portals': portals,
        'otherSources': other_sources,
        'propertiesWithoutPhoto': missing_photos,
        'propertiesWithoutPhotoTruncated': photo_coverage['noPhoto'] > len(missing_photos),
        'runs': [_summarise_run(r) for r in runs],
    }
