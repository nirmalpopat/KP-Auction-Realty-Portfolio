"""
Backfills the permanent bank officer contact directory (BankContact) from every property currently in the database.
Safe to re-run: contacts are only added or enriched, never removed.
"""
from django.core.management.base import BaseCommand

from auctions.bank_contacts import record_property_contacts
from auctions.models import BankContact, Property


class Command(BaseCommand):
    help = "Collect authorised-officer names and mobile numbers from all properties into the permanent bank contact directory."

    def handle(self, *args, **options):
        before = BankContact.objects.count()
        changed = sum(record_property_contacts(p) for p in Property.objects.all().iterator())
        after = BankContact.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f"Bank contact directory: {after} contacts ({after - before} new, {changed} added or enriched)."
        ))
