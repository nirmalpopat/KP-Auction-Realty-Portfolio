from pathlib import Path

views_path = Path(r"e:\Projects\Bank Auction\repo\backend\auctions\views.py")
text = views_path.read_text(encoding="utf-8").replace("\r\n", "\n")

old_qs = """def get_website_ready_queryset(force_refresh=False):
    \"\"\"
    Enforces Verified Assets & Accuracy Gate >= 85%:
    Includes all authentic bank auction properties with verified visual assets
    (Bank Surveyor Photos, Verified Scheme Photos, or Official SARFAESI Rule 8(6) Statutory Notices).
    \"\"\"
    return Property.objects.filter(
        is_website_ready=True,
        image_accuracy_score__gte=85,
    )"""

new_qs = """def get_website_ready_queryset(force_refresh=False):
    \"\"\"
    Enforces Architectural Rule 3 (Strict Real-Photos-Only & Accuracy Gate >= 85%):
    Includes ONLY properties with verified unit photos (BANK_SURVEYOR_PHOTO) or
    verified exact scheme/society building photos (VERIFIED_SCHEME_PHOTO) scoring >= 85/100.
    Excludes any property without verified photos or with template Notice/Blueprint/Cadastral graphics.
    \"\"\"
    return (
        Property.objects.filter(
            is_website_ready=True,
            has_verified_photo=True,
            image_accuracy_score__gte=85,
        )
        .exclude(real_photo_url='')
        .exclude(real_photo_url__icontains='notice')
        .exclude(real_photo_url__icontains='blueprint')
        .exclude(real_photo_url__icontains='cadastral')
        .exclude(real_photo_url__icontains='hecta')
        .exclude(bank__icontains='Scheduled Commercial Bank')
    )"""

if old_qs in text:
    text = text.replace(old_qs, new_qs, 1)

proxy_cls = """

import urllib.request


class BankImageCorsProxyView(APIView):
    \"\"\"
    Same-origin WebGL CORS proxy for official PSB Alliance Baanknet CDN images
    so Pannellum 360 WebGL canvas can load textures without cross-origin taint.
    \"\"\"
    def get(self, request):
        url = request.query_params.get('url', '').strip()
        if not url.startswith('https://cdn.baanknet.com/'):
            return Response(
                {'error': 'Only official cdn.baanknet.com URLs are permitted'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            ctype = 'image/png' if url.lower().endswith('.png') else 'image/jpeg'
            response = HttpResponse(data, content_type=ctype)
            response['Access-Control-Allow-Origin'] = '*'
            response['Cache-Control'] = 'public, max-age=86400'
            return response
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_502_BAD_GATEWAY)
"""

if "class BankImageCorsProxyView" not in text:
    text = text + proxy_cls

views_path.write_text(text, encoding="utf-8")
print("Patched views.py with strict readiness gate and BankImageCorsProxyView!")
