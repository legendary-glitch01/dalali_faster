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


def _jpeg(color='orange', size=(2400, 1600)):
    from io import BytesIO
    from PIL import Image
    from django.core.files.uploadedfile import SimpleUploadedFile
    buf = BytesIO()
    Image.new('RGB', size, color).save(buf, 'JPEG')
    return SimpleUploadedFile('plot.jpg', buf.getvalue(), content_type='image/jpeg')


class ListingPhotoTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='photo_seller', password='secret123')
        self.client.login(username='photo_seller', password='secret123')

    def _create(self, **extra):
        data = {'category': 'land', 'title': 'Plot with photos', 'region': 'Arusha', 'price': '9000000',
                'status': 'available', 'description': 'Flat plot.', 'contact_phone': '0712345678'}
        data.update(extra)
        return self.client.post('/listings/create/', data)

    def test_uploaded_photos_are_resized_served_and_shown(self):
        from apps.listings.models import ListingPhoto
        response = self._create(photos=[_jpeg('orange'), _jpeg('green')])
        self.assertEqual(response.status_code, 302)
        listing = Listing.objects.get(title='Plot with photos')
        photos = list(listing.photos.all())
        self.assertEqual(len(photos), 2)
        self.assertLessEqual(max(photos[0].width, photos[0].height), 1600)
        served = self.client.get(photos[0].url)
        self.assertEqual(served['Content-Type'], 'image/webp')
        self.assertIn('immutable', served['Cache-Control'])
        detail = self.client.get(f'/listings/{listing.pk}/')
        self.assertContains(detail, 'data-gallery-main')
        self.assertContains(self.client.get('/listings/'), photos[0].url)
        # Removing one photo on edit keeps the other.
        edit = {'category': 'land', 'title': 'Plot with photos', 'region': 'Arusha', 'price': '9000000',
                'status': 'available', 'description': 'Flat plot.', 'contact_phone': '0712345678',
                'remove_photos': [photos[0].pk]}
        self.assertEqual(self.client.post(f'/listings/{listing.pk}/edit/', edit).status_code, 302)
        self.assertEqual(list(ListingPhoto.objects.filter(listing=listing)), [photos[1]])

    def test_non_image_and_too_many_photos_are_rejected(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        bad = SimpleUploadedFile('notes.jpg', b'not an image', content_type='image/jpeg')
        response = self._create(photos=[bad])
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'not a photo we can read')
        response = self._create(photos=[_jpeg(size=(50, 50)) for _ in range(7)])
        self.assertContains(response, 'up to 6 photos')
        self.assertFalse(Listing.objects.exists())


class PickupRequestTests(TestCase):
    def setUp(self):
        owner = get_user_model().objects.create_user(username='dalali_owner', password='secret123')
        self.listing = Listing.objects.create(owner=owner, category='stay', title='Beach room', region='Zanzibar', price=90000)

    def _post(self, **extra):
        from datetime import timedelta
        from django.utils import timezone
        data = {'name': 'Neema', 'phone': '0754000111', 'pickup_place': 'Airport arrivals',
                'pickup_time': (timezone.localtime() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M'),
                'passengers': 2, 'note': ''}
        data.update(extra)
        return self.client.post(f'/listings/{self.listing.pk}/pickup/', data)

    def test_detail_page_offers_ways_to_get_there(self):
        page = self.client.get(f'/listings/{self.listing.pk}/')
        self.assertContains(page, 'Getting there')
        self.assertContains(page, 'google.com/maps/dir/?api=1&amp;destination=Zanzibar%2C%20Tanzania')
        self.assertContains(page, 'Request a pickup')

    def test_pickup_request_is_saved_and_shown_to_the_owner(self):
        response = self._post()
        self.assertRedirects(response, f'/listings/{self.listing.pk}/#getting-there', fetch_redirect_response=False)
        pickup = self.listing.pickups.get()
        self.assertEqual((pickup.name, pickup.passengers, pickup.status), ('Neema', 2, 'new'))
        self.assertEqual(pickup.whatsapp_number, '255754000111')
        self.client.login(username='dalali_owner', password='secret123')
        self.assertContains(self.client.get('/listings/mine/'), 'Airport arrivals')

    def test_pickup_in_the_past_is_rejected(self):
        response = self._post(pickup_time='2020-01-01T10:00')
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, 'Pick a time in the future', status_code=400)
        self.assertFalse(self.listing.pickups.exists())
