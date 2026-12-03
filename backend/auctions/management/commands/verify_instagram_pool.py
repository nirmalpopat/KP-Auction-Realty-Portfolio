import os
from django.core.management.base import BaseCommand
from auctions.models import Property, InstagramPost
from auctions.instagram.deal_enricher import extract_rich_deal_metadata
from auctions.instagram.preflight_verifier import InstagramPreFlightVerifier


class Command(BaseCommand):
    help = "Audits database candidate properties through the 4-layer Instagram Verification Suite before posting."

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=30, help='Number of candidates to audit (default: 30)')

    def handle(self, *args, **options):
        limit = options.get('limit', 30)
        self.stdout.write("=" * 75)
        self.stdout.write(self.style.NOTICE("🔍 RUNNING 4-LAYER INSTAGRAM PRE-FLIGHT VERIFICATION AUDIT"))
        self.stdout.write("=" * 75)

        verifier = InstagramPreFlightVerifier()
        candidates = list(Property.objects.filter(
            reserve_price__gt=0,
            has_verified_photo=True
        ).order_by('-id')[:limit])

        approved = []
        rejected = []

        for idx, prop in enumerate(candidates, start=1):
            rich = extract_rich_deal_metadata(prop)
            photo_url = prop.real_photo_url or prop.image_url
            res = verifier.audit_candidate(prop, rich, photo_url=photo_url)

            if res.passed:
                approved.append((prop, rich))
                self.stdout.write(self.style.SUCCESS(
                    f"[{idx:02d}] 🟢 APPROVED: {prop.property_id} | {rich['l1']} {rich['l2']} | {rich['location_str']}"
                ))
            else:
                rejected.append((prop, rich, res.rejection_reasons))
                self.stdout.write(self.style.WARNING(
                    f"[{idx:02d}] 🔴 BLOCKED:  {prop.property_id} | {prop.title[:40]}"
                ))
                for reason in res.rejection_reasons:
                    self.stdout.write(f"       ⚠️ {reason}")

        self.stdout.write("\n" + "=" * 75)
        self.stdout.write(self.style.NOTICE("📊 AUDIT SUMMARY"))
        self.stdout.write("=" * 75)
        self.stdout.write(f"Total Evaluated Candidates: {len(candidates)}")
        self.stdout.write(self.style.SUCCESS(f"✅ Approved For Instagram:   {len(approved)} ({len(approved)/len(candidates)*100:.1f}%)"))
        self.stdout.write(self.style.WARNING(f"❌ Blocked by Gatekeepers:   {len(rejected)} ({len(rejected)/len(candidates)*100:.1f}%)"))
        self.stdout.write("=" * 75)
