from django.db import migrations


def backfill(apps, schema_editor):
    from auctions.bank_contacts import record_contacts

    Property = apps.get_model('auctions', 'Property')
    BankContact = apps.get_model('auctions', 'BankContact')
    for p in Property.objects.all().iterator():
        record_contacts(
            BankContact,
            bank=p.bank, auction_id=p.auction_id, source=p.source,
            contact_details=p.contact_details, primary_phone=p.primary_phone,
            authorised_officer=p.authorised_officer, site_inspection=p.site_inspection,
        )


class Migration(migrations.Migration):

    dependencies = [
        ('auctions', '0010_bank_contact'),
    ]

    operations = [
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
