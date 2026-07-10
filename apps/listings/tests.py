from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.listings.models import Listing
from apps.listings.api_views import ListingListAPIView


class ListingApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='tester', password='secret123')
        Listing.objects.create(
            title='Cozy apartment',
            region='Dar es Salaam',
            price='180000',
            status='available',
            owner=self.user,
            description='Bright apartment near the beach.',
        )

    def test_listing_list_api_returns_real_listing_data(self):
        request = self.client.get('/api/v1/listings/')
        self.assertEqual(request.status_code, 200)
        payload = request.json()
        self.assertTrue(payload['success'])
        self.assertGreaterEqual(len(payload['data']), 1)
        self.assertEqual(payload['data'][0]['title'], 'Cozy apartment')
