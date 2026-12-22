from django.core.management.base import BaseCommand
from pages.models import District, ReferralService

TEMPLATES = [
    ("abunzi", "Abunzi committee",
     "Community mediators who help families settle disputes early", "Sector office"),
    ("legal_aid", "Legal aid (Access to Justice Bureau)",
     "Free legal guidance for families", "District office"),
    ("counsellor", "Family counsellor",
     "Ask your sector office, church or health centre", "Sector office"),
    ("registrar", "Civil registrar",
     "Marriage registration and certificates", "Sector office"),
]


class Command(BaseCommand):
    help = "Create the 4 standard referral services for every district."

    def handle(self, *args, **options):
        created = 0
        for idx, d in enumerate(District.objects.all().order_by("province__order", "order")):
            first_sector = d.sectors.first()
            for order, (kind, name, desc, place) in enumerate(TEMPLATES, start=1):
                if d.referrals.filter(kind=kind).exists():
                    continue
                ReferralService.objects.create(
                    kind=kind,
                    name=name,
                    description=desc,
                    district=d,
                    sector=first_sector,
                    location=f"{place}, {d.name} District",
                    order=order,
                )
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Created {created} referral service(s)."))