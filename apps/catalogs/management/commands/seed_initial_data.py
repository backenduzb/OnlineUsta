from django.core.management.base import BaseCommand

from apps.catalogs.models import Profession
from apps.regions.models import City, Region


class Command(BaseCommand):
    help = "Seed minimal regions, cities, and professions"

    def handle(self, *args, **options):
        regions = {
            "Tashkent": ["Yunusobod", "Mirzo-Ulugbek", "Chilonzor"],
            "Samarkand": ["Samarkand City", "Urgut"],
        }
        professions = ["Santexnik", "Suvoqchi", "Elektrik", "Betonchi"]

        for region_name, cities in regions.items():
            region, _ = Region.objects.get_or_create(name=region_name)
            for city_name in cities:
                City.objects.get_or_create(region=region, name=city_name)

        for name in professions:
            Profession.objects.get_or_create(name=name, defaults={"is_active": True})

        self.stdout.write(self.style.SUCCESS("Seed data created."))
