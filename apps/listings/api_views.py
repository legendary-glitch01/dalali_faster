from django.views import View
from django.http import JsonResponse

class ListingListAPIView(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'data': [],
            'message': 'Listing API is available.'
        })

class ListingDetailAPIView(View):
    def get(self, request, pk, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'id': str(pk),
            'data': {},
            'message': 'Listing detail endpoint is available.'
        })
 
