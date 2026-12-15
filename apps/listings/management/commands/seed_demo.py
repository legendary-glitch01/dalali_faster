"""Fill an empty database with sample plots, stays and cars so every page has something to show.

Usage: python manage.py seed_demo           (skips if listings already exist)
       python manage.py seed_demo --force   (adds the samples anyway)
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.listings.models import Listing

SAMPLES = [
    ('land', 'Surveyed 20×30 plot near Kigamboni ferry', 'Dar es Salaam', 4_500_000, 'Title deed ready, 10 minutes from the ferry, electricity on the street.'),
    ('land', 'Half-acre plot with mountain view, Usa River', 'Arusha', 18_000_000, 'Fenced, water connection, quiet residential area below Mt Meru.'),
    ('land', 'Beach plot, 1,200 m², Paje', 'Zanzibar', 95_000_000, 'Direct beach access on the east coast. Investor licence support available.'),
    ('land', 'Five-acre farm with borehole, Mvomero', 'Morogoro', 12_500_000, 'Fertile red soil, borehole, 3 km from the tarmac road.'),
    ('land', 'Corner commercial plot, Ipagala', 'Dodoma', 38_000_000, 'Main road frontage in the capital, zoned for shops and offices.'),
    ('stay', 'Clean self-contained room, Sinza', 'Dar es Salaam', 35_000, 'Guesthouse with Wi-Fi, fan and breakfast. Close to buses.'),
    ('stay', 'Stone Town boutique room with rooftop', 'Zanzibar', 180_000, 'Restored Swahili house, rooftop breakfast, sea view at sunset.'),
    ('stay', 'Safari lodge tent at the crater rim', 'Arusha', 950_000, 'Five-star tented suite, full board and game drives on request.'),
    ('stay', 'Lakeside hotel room, Capri Point', 'Mwanza', 120_000, 'Lake Victoria views, airport pickup, conference hall.'),
    ('stay', 'Oceanfront suite, Masaki', 'Dar es Salaam', 720_000, 'Five-star suite with pool, spa and business lounge.'),
    ('car', 'Toyota IST 2008, low mileage', 'Dar es Salaam', 13_500_000, 'Private seller, 92,000 km, service history, fresh inspection.'),
    ('car', 'Toyota Land Cruiser Prado TX 2016', 'Arusha', 92_000_000, 'Dealer stock, safari-ready, diesel, 4x4, one owner.'),
    ('car', 'Suzuki Swift 2019 automatic', 'Mwanza', 24_000_000, 'Dealer warranty, fuel saver, ideal city car.'),
    ('car', 'Toyota Hilux double cabin 2021', 'Dodoma', 135_000_000, 'Company-maintained, 4x4, ready for site work.'),
]


class Command(BaseCommand):
    help = 'Add sample plots, stays and cars for demos.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')

    def handle(self, *args, **options):
        if Listing.objects.exists() and not options['force']:
            self.stdout.write('Listings already exist; nothing added. Use --force to add samples anyway.')
            return
        owner, _ = get_user_model().objects.get_or_create(username='dalali_demo', defaults={'first_name': 'Dalali Faster demo'})
        for category, title, region, price, description in SAMPLES:
            Listing.objects.create(
                owner=owner, category=category, title=title, region=region,
                price=price, description=description, contact_phone='+255 700 000 000',
            )
        self.stdout.write(self.style.SUCCESS(f'Added {len(SAMPLES)} sample listings.'))
