"""Shared browse filters: category, budget range, region and free text."""
from decimal import Decimal, InvalidOperation

from django.db.models import Q

from .models import Listing

REGIONS = [
    'Dar es Salaam', 'Arusha', 'Zanzibar', 'Dodoma', 'Mwanza', 'Mbeya',
    'Moshi', 'Tanga', 'Morogoro', 'Iringa', 'Bagamoyo', 'Nairobi', 'Kampala', 'Kigali',
]

# Budget ladders per category, so a visitor can pick "what I can afford" in one tap.
BUDGET_STEPS = {
    'land': [
        ('Up to TSh 5M', 0, 5_000_000),
        ('TSh 5M – 20M', 5_000_000, 20_000_000),
        ('TSh 20M – 80M', 20_000_000, 80_000_000),
        ('Above TSh 80M', 80_000_000, None),
    ],
    'stay': [
        ('Guesthouse · under 50K', 0, 50_000),
        ('Mid-range · 50K – 200K', 50_000, 200_000),
        ('Upscale · 200K – 600K', 200_000, 600_000),
        ('5-star · above 600K', 600_000, None),
    ],
    'car': [
        ('Up to TSh 15M', 0, 15_000_000),
        ('TSh 15M – 40M', 15_000_000, 40_000_000),
        ('TSh 40M – 100M', 40_000_000, 100_000_000),
        ('Above TSh 100M', 100_000_000, None),
    ],
}

CATEGORY_META = {
    'land': {
        'slug': 'land', 'label': 'Plots & land', 'short': 'Plots', 'sw': 'Viwanja',
        'blurb': 'Surveyed plots, farms and beach land, from a first plot in Kigamboni to acres in Arusha.',
        'unit': '',
    },
    'stay': {
        'slug': 'stay', 'label': 'Stays & hotels', 'short': 'Stays', 'sw': 'Malazi',
        'blurb': 'A clean local guesthouse or a five-star suite in Zanzibar. Pick your price per night.',
        'unit': ' / night',
    },
    'car': {
        'slug': 'car', 'label': 'Cars', 'short': 'Cars', 'sw': 'Magari',
        'blurb': 'Dealers and private sellers, from a city runabout to a safari-ready Land Cruiser.',
        'unit': '',
    },
}


def _to_decimal(value):
    if value in (None, ''):
        return None
    try:
        return Decimal(str(value).replace(',', ''))
    except InvalidOperation:
        return None


def read_filters(params, category=None):
    """Return the cleaned filter values from a GET QueryDict."""
    cat = category or params.get('category', '')
    if cat not in CATEGORY_META:
        cat = ''
    min_price = _to_decimal(params.get('min_price'))
    max_price = _to_decimal(params.get('max_price'))
    budget = params.get('budget', '')
    if budget and '-' in budget and min_price is None and max_price is None:
        low, high = budget.split('-', 1)
        min_price, max_price = _to_decimal(low), _to_decimal(high)
        if min_price == 0:
            min_price = None
    return {
        'q': params.get('q', '').strip(),
        'category': cat,
        'region': params.get('region', '').strip(),
        'min_price': min_price,
        'max_price': max_price,
    }


def apply_filters(queryset, filters):
    if filters['category']:
        queryset = queryset.filter(category=filters['category'])
    if filters['region']:
        queryset = queryset.filter(region__icontains=filters['region'])
    if filters['min_price'] is not None:
        queryset = queryset.filter(price__gte=filters['min_price'])
    if filters['max_price'] is not None:
        queryset = queryset.filter(price__lte=filters['max_price'])
    if filters['q']:
        q = filters['q']
        queryset = queryset.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(region__icontains=q))
    return queryset


def with_photos(queryset):
    """Prefetch each listing's photos without loading the image bytes."""
    from django.db.models import Prefetch
    from .models import ListingPhoto
    return queryset.prefetch_related(Prefetch('photos', queryset=ListingPhoto.objects.defer('data')))


def public_listings():
    return with_photos(Listing.objects.filter(status__in=['available', 'reserved']).select_related('owner'))
