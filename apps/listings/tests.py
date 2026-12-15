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


class BrowsePageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='seller', password='secret123')
        Listing.objects.create(title='Cheap plot', category='land', region='Arusha', price=3_000_000, owner=self.user)
        Listing.objects.create(title='Big plot', category='land', region='Dar es Salaam', price=90_000_000, owner=self.user)
        Listing.objects.create(title='Guesthouse room', category='stay', region='Zanzibar', price=40_000, owner=self.user)
        Listing.objects.create(title='Old draft', category='car', price=1, status='draft', owner=self.user)

    def titles(self, response):
        return sorted(l.title for l in response.context['listings'])

    def test_category_page_filters_by_budget(self):
        response = self.client.get('/listings/category/land/?max_price=5000000')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.titles(response), ['Cheap plot'])

    def test_search_accepts_budget_range_and_region(self):
        response = self.client.get('/listings/search/?category=land&budget=20000000-&region=Dar')
        self.assertEqual(self.titles(response), ['Big plot'])

    def test_drafts_are_hidden_and_unknown_category_404s(self):
        self.assertNotIn('Old draft', self.titles(self.client.get('/listings/')))
        self.assertEqual(self.client.get('/listings/category/boats/').status_code, 404)

    def test_every_public_page_renders(self):
        listing = Listing.objects.get(title='Cheap plot')
        for url in ['/', '/listings/', '/listings/search/?q=plot', '/listings/category/stay/', f'/listings/{listing.pk}/',
                    '/listings/map/', '/listings/favorites/', '/auth/client/', '/auth/dalali/', '/auth/enterprise/',
                    '/accounts/login/', '/payments/subscribe/', '/payments/wallet/', '/ai/chat/']:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_owner_pages_render(self):
        self.client.login(username='seller', password='secret123')
        listing = Listing.objects.get(title='Cheap plot')
        for url in ['/listings/mine/', '/listings/create/', f'/listings/{listing.pk}/edit/', f'/listings/{listing.pk}/delete/']:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_create_listing(self):
        self.client.login(username='seller', password='secret123')
        response = self.client.post('/listings/create/', {
            'category': 'car', 'title': 'Vitz 2010', 'region': 'Mwanza', 'price': '12000000',
            'status': 'available', 'description': '', 'image_url': '', 'contact_phone': '0712 345 678',
        })
        self.assertRedirects(response, '/listings/mine/')
        car = Listing.objects.get(title='Vitz 2010')
        self.assertEqual(car.whatsapp_number, '255712345678')


class AIChatFallbackTests(TestCase):
    def test_chat_without_key_returns_fallback_answer(self):
        response = self.client.post('/ai/chat/', {'message': 'Plot in Dar under 10M'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('response', response.json())
