 from .models import Region


def listing_categories(request):
    """Add listing categories and regions to all templates"""
    return {
        'all_regions': Region.objects.all().order_by('name'),
        'listing_types': [
            ('accommodation', 'Makazi'),
            ('land', 'Viwanja'),
            ('vehicle', 'Magari'),
        ],
    }
