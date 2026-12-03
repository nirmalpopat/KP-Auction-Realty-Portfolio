"""
Re-runs the photo provenance / accuracy check on stored properties, e.g. after the accuracy rules or the
Street View registry change. Saving a Property re-evaluates its photos (`Property.update_readiness_flags`).

    python manage.py refresh_photo_accuracy               # properties without a photo
    python manage.py refresh_photo_accuracy --all         # every property
    python manage.py refresh_photo_accuracy --dry-run     # report only
"""
from collections import Counter

from django.core.management.base import BaseCommand
from django.db import transaction

from auctions.models import Property


class Command(BaseCommand):
    help = "Re-evaluate property photos with the current accuracy rules and report what changed."

    def add_arguments(self, parser):
        parser.add_argument('--all', action='store_true', help='Re-check every property, not only those without a photo')
        parser.add_argument('--dry-run', action='store_true', help='Report the changes without saving them')

    def handle(self, *args, **options):
        qs = Property.objects.all() if options['all'] else Property.objects.filter(image_url='')
        checked = qs.count()
        before_after = Counter()
        gained = []
        with transaction.atomic():
            for prop in qs.iterator():
                before = prop.image_match_type
                had_photo = bool(prop.image_url)
                prop.update_readiness_flags()
                before_after[(before, prop.image_match_type)] += 1
                if prop.image_url and not had_photo:
                    gained.append(prop)
                if not options['dry_run']:
                    prop.save()
            if options['dry_run']:
                transaction.set_rollback(True)

        for (before, after), n in sorted(before_after.items(), key=lambda x: -x[1]):
            self.stdout.write(f"  {before or '-'} -> {after}: {n}")
        for prop in gained:
            self.stdout.write(f"  + {prop.property_id} | {prop.title[:70]} | {prop.image_match_type} {prop.image_accuracy_score}/100")
        verb = 'Would add' if options['dry_run'] else 'Added'
        self.stdout.write(self.style.SUCCESS(f"{verb} a photo to {len(gained)} of {checked} properties checked."))
