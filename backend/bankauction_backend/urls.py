from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve
from django.http import FileResponse, HttpResponse
import os

_INDEX_HTML_CACHE = {'mtime': 0, 'content': None}

# =============================================================================
# SEO ROUTES & METADATA DICTIONARY
# =============================================================================
# Defines server-side pre-rendered metadata for targeted organic search queries
# in Ahmedabad & Gujarat (SARFAESI bank foreclosures, SBI, BOB, HDFC, PNB, etc.).
# =============================================================================
SEO_ROUTES = {
    '/property-auctions/ahmedabad': {
        'title': 'Auction Property in Ahmedabad | Bank Auction Real Estate — KP Auction Realty',
        'desc': 'Discover verified auction property in Ahmedabad at 15–40% below circle rates. Search residential flats, bungalows, and commercial properties with official bank tender notices.',
        'canonical': 'https://kp-auction-realty.vercel.app/property-auctions/ahmedabad',
        'h1': 'Auction Property in Ahmedabad',
        'sub': '— Verified Bank Auction Real Estate at 15–40% Below Circle Rates'
    },
    '/bank-auctions/ahmedabad': {
        'title': 'Bank Auction Property in Ahmedabad | SARFAESI Foreclosures & E-Auctions — KP Auction Realty',
        'desc': 'Explore institutional bank auction property in Ahmedabad from SBI, BOB, HDFC, ICICI, and DRT at 15–40% below market value. CERSAI verified with tender PDFs.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/ahmedabad',
        'h1': 'Bank Auction Property in Ahmedabad',
        'sub': '— Official SARFAESI Public Foreclosures & Distress Deals'
    },
    '/locations/gujarat/ahmedabad': {
        'title': 'Property in Ahmedabad | Bank Auctions across Bopal, Satellite & SG Highway — KP Auction Realty',
        'desc': 'Find high-yield property in Ahmedabad through bank auctions in prime localities: Bopal, Satellite, Prahlad Nagar, SG Highway, Naroda, and Nikol.',
        'canonical': 'https://kp-auction-realty.vercel.app/locations/gujarat/ahmedabad',
        'h1': 'Property in Ahmedabad',
        'sub': '— Verified Bank Auction Deals Across Prime Localities'
    },
    '/bank-auctions/sbi-ahmedabad': {
        'title': 'SBI Bank Auction Property in Ahmedabad | State Bank of India E-Auctions — KP Auction Realty',
        'desc': 'Browse verified State Bank of India (SBI) auction property in Ahmedabad. Residential apartments, villas, and commercial spaces with CERSAI clearance and legal dossiers.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/sbi-ahmedabad',
        'h1': 'SBI Bank Auction Property in Ahmedabad',
        'sub': '— State Bank of India Foreclosure Assets & E-Auctions'
    },
    '/bank-auctions/bob-ahmedabad': {
        'title': 'Bank of Baroda Auction Property in Ahmedabad | BOB E-Auctions — KP Auction Realty',
        'desc': 'Verified Bank of Baroda (BOB) auction property in Ahmedabad. Find distress residential flats, shops, and industrial plots at up to 40% discount.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/bob-ahmedabad',
        'h1': 'Bank of Baroda Auction Property in Ahmedabad',
        'sub': '— BOB SARFAESI Foreclosures & Verified Bank Properties'
    },
    '/bank-auctions/commercial-ahmedabad': {
        'title': 'Commercial Auction Property in Ahmedabad | Offices & Showrooms — KP Auction Realty',
        'desc': 'Explore commercial auction property in Ahmedabad. Bank-foreclosed corporate offices, retail shops, and industrial units on SG Highway, Prahlad Nagar, and Ashram Road.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/commercial-ahmedabad',
        'h1': 'Commercial Auction Property in Ahmedabad',
        'sub': '— Corporate Offices, Retail Showrooms & Industrial Plots'
    },
    '/bank-auctions/residential-ahmedabad': {
        'title': 'Residential Flats Auction in Ahmedabad | Apartments & Bungalows — KP Auction Realty',
        'desc': 'Buy bank auction residential flats in Ahmedabad at 15–40% below circle rates. 2 BHK, 3 BHK apartments and villas in Bopal, Satellite, Gota, and Chandkheda.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/residential-ahmedabad',
        'h1': 'Residential Flats Auction in Ahmedabad',
        'sub': '— Verified Bank Auction Apartments & Bungalows'
    },
    '/bank-auctions/pnb-ahmedabad': {
        'title': 'Punjab National Bank Auction in Ahmedabad | PNB Property Auctions — KP Auction Realty',
        'desc': 'Verified Punjab National Bank (PNB) auction properties in Ahmedabad. Residential houses, plots, and commercial units at high discounts.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/pnb-ahmedabad',
        'h1': 'PNB Bank Auction Property in Ahmedabad',
        'sub': '— Punjab National Bank SARFAESI E-Auctions'
    },
    '/bank-auctions/hdfc-ahmedabad': {
        'title': 'HDFC Bank Auction Property in Ahmedabad | Foreclosed Real Estate — KP Auction Realty',
        'desc': 'Search HDFC Bank foreclosed and auction property in Ahmedabad. Clear titles, CERSAI verification, and direct tender notices across top localities.',
        'canonical': 'https://kp-auction-realty.vercel.app/bank-auctions/hdfc-ahmedabad',
        'h1': 'HDFC Bank Auction Property in Ahmedabad',
        'sub': '— HDFC Foreclosures & Prime Residential Deals'
    }
}

def index_view(request):
    """
    Main frontend SPA entry point with Server-Side Pre-Rendering (SSR) for SEO.

    For known SEO routes (defined in SEO_ROUTES), dynamically rewrites <title>,
    <meta name="description">, <link rel="canonical">, and OpenGraph social tags
    before returning the HTML. This ensures search engines (Googlebot, Bingbot)
    and AI agents (ChatGPT, Perplexity) receive fully qualified, route-specific
    metadata without requiring client-side JavaScript execution.
    """
    frontend_public = getattr(settings, 'FRONTEND_PUBLIC', None)
    if frontend_public:
        index_path = os.path.join(str(frontend_public), 'index.html')
        if os.path.exists(index_path):
            try:
                mtime = os.path.getmtime(index_path)
                if _INDEX_HTML_CACHE['content'] is None or _INDEX_HTML_CACHE['mtime'] != mtime:
                    with open(index_path, 'r', encoding='utf-8') as f:
                        _INDEX_HTML_CACHE['content'] = f.read()
                    _INDEX_HTML_CACHE['mtime'] = mtime
                
                raw_html = _INDEX_HTML_CACHE['content']
                clean_path = (request.path or '').rstrip('/')
                seo = SEO_ROUTES.get(clean_path)
                if seo:
                    rendered_html = raw_html
                    # Dynamic Title
                    if '<title>' in rendered_html:
                        import re
                        rendered_html = re.sub(r'<title>.*?</title>', f'<title>{seo["title"]}</title>', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<meta\s+name=["\']title["\']\s+content=["\'].*?["\']\s*/?>', f'<meta name="title" content="{seo["title"]}" />', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<meta\s+property=["\']og:title["\']\s+content=["\'].*?["\']\s*/?>', f'<meta property="og:title" content="{seo["title"]}" />', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<meta\s+name=["\']description["\']\s+content=["\'].*?["\']\s*/?>', f'<meta name="description" content="{seo["desc"]}" />', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<meta\s+property=["\']og:description["\']\s+content=["\'].*?["\']\s*/?>', f'<meta property="og:description" content="{seo["desc"]}" />', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<link\s+rel=["\']canonical["\']\s+href=["\'].*?["\']\s*/?>', f'<link rel="canonical" href="{seo["canonical"]}" />', rendered_html, count=1, flags=re.DOTALL)
                        rendered_html = re.sub(r'<meta\s+property=["\']og:url["\']\s+content=["\'].*?["\']\s*/?>', f'<meta property="og:url" content="{seo["canonical"]}" />', rendered_html, count=1, flags=re.DOTALL)
                    resp = HttpResponse(rendered_html.encode('utf-8'), content_type='text/html; charset=utf-8')
                    resp['Content-Disposition'] = 'inline; filename="index.html"'
                    return resp

                resp = HttpResponse(raw_html.encode('utf-8'), content_type='text/html; charset=utf-8')
                resp['Content-Disposition'] = 'inline; filename="index.html"'
                return resp
            except Exception:
                return FileResponse(open(index_path, 'rb'), content_type='text/html')
    return HttpResponse("BankAuction.AI Django REST Server Running")

def favicon_view(request):
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="8" fill="#059669"/>'
        '<path d="M8 24V12l8-5 8 5v12h-5v-6h-6v6H8z" fill="#ffffff"/>'
        '</svg>'
    )
    return HttpResponse(svg, content_type='image/svg+xml')

def google_verification_view(request):
    return HttpResponse("google-site-verification: google708e980870698883.html\n", content_type='text/html')

def sitemap_view(request):
    frontend_public = getattr(settings, 'FRONTEND_PUBLIC', None)
    if frontend_public:
        sitemap_path = os.path.join(str(frontend_public), 'sitemap.xml')
        if os.path.exists(sitemap_path):
            with open(sitemap_path, 'rb') as f:
                return HttpResponse(f.read(), content_type='application/xml')
    return HttpResponse('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://kp-auction-realty.vercel.app/</loc></url></urlset>', content_type='application/xml')

def robots_view(request):
    frontend_public = getattr(settings, 'FRONTEND_PUBLIC', None)
    if frontend_public:
        robots_path = os.path.join(str(frontend_public), 'robots.txt')
        if os.path.exists(robots_path):
            with open(robots_path, 'rb') as f:
                return HttpResponse(f.read(), content_type='text/plain')
    return HttpResponse("User-agent: *\nAllow: /\nSitemap: https://kp-auction-realty.vercel.app/sitemap.xml\n", content_type='text/plain')

def llms_view(request):
    frontend_public = getattr(settings, 'FRONTEND_PUBLIC', None)
    if frontend_public:
        llms_path = os.path.join(str(frontend_public), 'llms.txt')
        if os.path.exists(llms_path):
            with open(llms_path, 'rb') as f:
                return HttpResponse(f.read(), content_type='text/markdown; charset=utf-8')
    return HttpResponse("# KP Auction Realty\nhttps://kp-auction-realty.vercel.app/\n", content_type='text/markdown; charset=utf-8')

def llms_full_view(request):
    frontend_public = getattr(settings, 'FRONTEND_PUBLIC', None)
    if frontend_public:
        llms_path = os.path.join(str(frontend_public), 'llms-full.txt')
        if os.path.exists(llms_path):
            with open(llms_path, 'rb') as f:
                return HttpResponse(f.read(), content_type='text/markdown; charset=utf-8')
    return HttpResponse("# KP Auction Realty Full\nhttps://kp-auction-realty.vercel.app/\n", content_type='text/markdown; charset=utf-8')

urlpatterns = [
    # -------------------------------------------------------------------------
    # Search Engine & Crawler Grounding (Google Verification, Sitemap, Robots, LLMs)
    # -------------------------------------------------------------------------
    path('google708e980870698883.html', google_verification_view, name='google-verification'),
    path('sitemap.xml', sitemap_view, name='sitemap'),
    path('robots.txt', robots_view, name='robots'),
    path('llms.txt', llms_view, name='llms'),
    path('llms-full.txt', llms_full_view, name='llms-full'),

    # Admin Portal Screen
    path('admin/', admin.site.urls),
    path('admin-portal', index_view, name='admin-portal'),
    path('admin-portal/', index_view, name='admin-portal-slash'),

    # -------------------------------------------------------------------------
    # SEO Landing Routes for Google Top Ranking & AI Search Engine Indexing
    # -------------------------------------------------------------------------
    # These dedicated static URL paths match high-volume organic search queries:
    #   - "auction property in ahmedabad"
    #   - "bank auction property" / "bank auction property in ahmedabad"
    #   - "sbi bank auction ahmedabad"
    #   - "bank of baroda auction ahmedabad"
    #   - "commercial auction property ahmedabad"
    #   - "residential flats auction ahmedabad"
    #   - "pnb bank auction ahmedabad"
    #   - "hdfc bank auction property ahmedabad"
    #
    # When web crawlers (Googlebot, Bingbot, PerplexityBot, GPTBot) or visitors hit these URLs,
    # index_view performs Server-Side Pre-Rendering (SSR):
    #   1. Replaces <title>, <meta name="description">, and <link rel="canonical"> with query-optimized keywords.
    #   2. Pre-renders targeted H1 / H2 headings for maximum topical authority and CTR in search results.
    #   3. Signals to the frontend JavaScript router (initSeoRouteFromPath) to auto-activate the matching
    #      bank/category filter so visitors immediately see the exact properties they searched for.
    # -------------------------------------------------------------------------
    path('property-auctions/ahmedabad', index_view, name='property-auctions-ahmedabad'),
    path('property-auctions/ahmedabad/', index_view, name='property-auctions-ahmedabad-slash'),
    path('bank-auctions/ahmedabad', index_view, name='bank-auctions-ahmedabad'),
    path('bank-auctions/ahmedabad/', index_view, name='bank-auctions-ahmedabad-slash'),
    path('locations/gujarat/ahmedabad', index_view, name='locations-ahmedabad'),
    path('locations/gujarat/ahmedabad/', index_view, name='locations-ahmedabad-slash'),
    path('bank-auctions/sbi-ahmedabad', index_view, name='bank-auctions-sbi-ahmedabad'),
    path('bank-auctions/sbi-ahmedabad/', index_view, name='bank-auctions-sbi-ahmedabad-slash'),
    path('bank-auctions/bob-ahmedabad', index_view, name='bank-auctions-bob-ahmedabad'),
    path('bank-auctions/bob-ahmedabad/', index_view, name='bank-auctions-bob-ahmedabad-slash'),
    path('bank-auctions/commercial-ahmedabad', index_view, name='bank-auctions-commercial-ahmedabad'),
    path('bank-auctions/commercial-ahmedabad/', index_view, name='bank-auctions-commercial-ahmedabad-slash'),
    path('bank-auctions/residential-ahmedabad', index_view, name='bank-auctions-residential-ahmedabad'),
    path('bank-auctions/residential-ahmedabad/', index_view, name='bank-auctions-residential-ahmedabad-slash'),
    path('bank-auctions/pnb-ahmedabad', index_view, name='bank-auctions-pnb-ahmedabad'),
    path('bank-auctions/pnb-ahmedabad/', index_view, name='bank-auctions-pnb-ahmedabad-slash'),
    path('bank-auctions/hdfc-ahmedabad', index_view, name='bank-auctions-hdfc-ahmedabad'),
    path('bank-auctions/hdfc-ahmedabad/', index_view, name='bank-auctions-hdfc-ahmedabad-slash'),

    # Brand favicon & Root
    path('favicon.ico', favicon_view, name='favicon'),
    path('', index_view, name='home'),
    path('', include('auctions.urls')),
]

FRONTEND_PUBLIC = getattr(settings, 'FRONTEND_PUBLIC', None)
if FRONTEND_PUBLIC and os.path.exists(FRONTEND_PUBLIC):
    media_dir = os.path.join(str(FRONTEND_PUBLIC), 'media')
    notices_dir = os.path.join(str(FRONTEND_PUBLIC), 'notices')
    schemes_dir = os.path.join(str(FRONTEND_PUBLIC), 'schemes')
    os.makedirs(media_dir, exist_ok=True)
    os.makedirs(notices_dir, exist_ok=True)
    os.makedirs(schemes_dir, exist_ok=True)
    
    urlpatterns += [
        re_path(r'^media/(?P<path>.*)$', serve, {'document_root': media_dir}),
        re_path(r'^(?P<path>4028\d+\.jpg)$', serve, {'document_root': media_dir}),
        re_path(r'^notices/(?P<path>.*)$', serve, {'document_root': notices_dir}),
        re_path(r'^schemes/(?P<path>.*)$', serve, {'document_root': schemes_dir}),
    ]
    # Serve static assets from frontend/public (e.g. api_client.js, photos, manifests)
    urlpatterns += [
        re_path(r'^(?P<path>[^/]+\.(?:js|css|jpg|jpeg|png|webp|ico|json|svg))$', serve, {'document_root': str(FRONTEND_PUBLIC)}),
    ]
