"""Fill an empty database with sample plots, stays and cars so every page has something to show.

Sample listings are marked as samples on the site. Each run also refreshes the
sample flag and photo of the samples already in the database.

Usage: python manage.py seed_demo           (adds samples only if no listings exist)
       python manage.py seed_demo --force   (adds the samples anyway)
"""
from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand
from django.templatetags.static import static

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


# Freely licensed photos of similar places (credited on /credits/), by sample title.
SAMPLE_PHOTOS = {
    'Surveyed 20×30 plot near Kigamboni ferry': 'img/samples/plot-coast.webp',
    'Half-acre plot with mountain view, Usa River': 'img/samples/plot-arusha.webp',
    'Beach plot, 1,200 m², Paje': 'img/scenes/changuu-shore-960.webp',
    'Five-acre farm with borehole, Mvomero': 'img/samples/plot-farm.webp',
    'Corner commercial plot, Ipagala': 'img/samples/plot-road.webp',
    'Clean self-contained room, Sinza': 'img/samples/stay-lodge.webp',
    'Stone Town boutique room with rooftop': 'img/scenes/stone-town-960.webp',
    'Safari lodge tent at the crater rim': 'img/samples/stay-bush.webp',
    'Lakeside hotel room, Capri Point': 'img/samples/stay-mwanza.webp',
    'Oceanfront suite, Masaki': 'img/samples/stay-ocean.webp',
    'Toyota IST 2008, low mileage': 'img/samples/car-wash.webp',
    'Toyota Land Cruiser Prado TX 2016': 'img/samples/car-safari.webp',
    'Toyota Hilux double cabin 2021': 'img/samples/car-4x4.webp',
}


def sample_photo_url(title):
    path = SAMPLE_PHOTOS.get(title)
    return static(path) if path and finders.find(path) else ''


class Command(BaseCommand):
    help = 'Add sample plots, stays and cars for demos.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true')

    def handle(self, *args, **options):
        refreshed = self.refresh_existing_samples()
        if refreshed:
            self.stdout.write(f'Refreshed {refreshed} sample listings.')
        if Listing.objects.exists() and not options['force']:
            self.stdout.write('Listings already exist; nothing added. Use --force to add samples anyway.')
            return
        owner, _ = get_user_model().objects.get_or_create(username='dalali_demo', defaults={'first_name': 'Dalali Faster demo'})
        for category, title, region, price, description in SAMPLES:
            Listing.objects.create(
                owner=owner, category=category, title=title, region=region,
                price=price, description=description, is_sample=True, image_url=sample_photo_url(title),
            )
        self.stdout.write(self.style.SUCCESS(f'Added {len(SAMPLES)} sample listings.'))

    def refresh_existing_samples(self):
        """Mark the demo account's listings as samples and give them their sample photo."""
        count = 0
        for listing in Listing.objects.filter(owner__username='dalali_demo'):
            photo = sample_photo_url(listing.title)
            changed = not listing.is_sample
            listing.is_sample = True
            if photo and (not listing.image_url or listing.image_url.startswith('/static/')):
                changed = changed or listing.image_url != photo
                listing.image_url = photo
            if changed:
                listing.save(update_fields=['is_sample', 'image_url', 'updated_at'])
                count += 1
        return count
