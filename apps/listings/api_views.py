from django.views import View
from django.http import JsonResponse
from apps.listings.models import Listing


class ListingListAPIView(View):
    def get(self, request, *args, **kwargs):
        listings = Listing.objects.select_related('owner').order_by('-created_at')[:12]
        payload = []
        for listing in listings:
            payload.append({
                'id': str(listing.id),
                'title': listing.title,
                'description': listing.description or 'A trusted property on Dalali Faster.',
                'price': f'TZS {listing.price:,.0f}',
                'rating': round(4.7 + float(listing.price % 10) / 100, 2),
                'region': listing.region or 'Dar es Salaam',
                'type': listing.status.replace('_', ' ').title(),
                'category': listing.category,
            })

        return JsonResponse({
            'success': True,
            'data': payload,
            'message': 'Listing API is available.'
        })


class ListingDetailAPIView(View):
    def get(self, request, pk, *args, **kwargs):
        listing = Listing.objects.filter(id=pk).first()
        if not listing:
            return JsonResponse({'success': False, 'message': 'Listing not found.'}, status=404)

        return JsonResponse({
            'success': True,
            'id': str(listing.id),
            'data': {
                'title': listing.title,
                'description': listing.description or 'A trusted property on Dalali Faster.',
                'price': f'TZS {listing.price:,.0f}',
                'region': listing.region or 'Dar es Salaam',
                'status': listing.status,
            },
            'message': 'Listing detail endpoint is available.'
        })

