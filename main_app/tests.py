from django.test import TestCase
from django.urls import reverse

from .models import UserRole


class PersonaAuthTests(TestCase):
    def test_dalali_registration_redirects_to_dalali_dashboard(self):
        response = self.client.post(
            reverse('main_app:persona_auth', args=['dalali']),
            {
                'form_type': 'register',
                'full_name': 'Asha Mushi',
                'username': 'asha_agent',
                'email': 'asha@example.com',
                'phone': '+255712345678',
                'agency_name': 'Bright Estates',
                'password': 'supersecret123',
                'confirm_password': 'supersecret123',
            },
        )

        self.assertRedirects(response, reverse('main_app:dashboard', args=['dalali']))
        self.assertTrue(UserRole.objects.filter(user__username='asha_agent', role='dalali').exists())
        profile = UserRole.objects.get(user__username='asha_agent')
        self.assertEqual(profile.agency_name, 'Bright Estates')

    def test_enterprise_registration_stores_company_name(self):
        response = self.client.post(
            reverse('main_app:persona_auth', args=['enterprise']),
            {
                'form_type': 'register',
                'full_name': 'Nadia Omar',
                'username': 'nadia_enterprise',
                'email': 'nadia@example.com',
                'phone': '+255765432109',
                'company_name': 'Northstar Hospitality',
                'password': 'supersecret123',
                'confirm_password': 'supersecret123',
            },
        )

        self.assertRedirects(response, reverse('main_app:dashboard', args=['enterprise']))
        profile = UserRole.objects.get(user__username='nadia_enterprise')
        self.assertEqual(profile.company_name, 'Northstar Hospitality')


class PhotoSceneTests(TestCase):
    def test_every_photo_in_a_set_has_credits_and_files(self):
        from pathlib import Path
        from django.conf import settings
        from .photos import PHOTO_SETS, credits
        info = credits()
        static_dir = Path(settings.BASE_DIR) / 'main_app' / 'static' / 'img' / 'scenes'
        samples = Path(settings.BASE_DIR) / 'main_app' / 'static' / 'img' / 'samples'
        for slug, photo in info.items():
            if photo.get('kind') == 'sample':
                self.assertTrue((samples / f'{slug}.webp').exists(), f'{slug}.webp missing')
        for name, slugs in PHOTO_SETS.items():
            for slug in slugs:
                self.assertIn(slug, info, f'{slug} in set {name} has no credit')
                for width in (960, 1920):
                    self.assertTrue((static_dir / f'{slug}-{width}.webp').exists(), f'{slug}-{width}.webp missing')

    def test_home_shows_photo_slideshow_and_credits_page_lists_photographers(self):
        home = self.client.get(reverse('main_app:index'))
        self.assertContains(home, 'data-slides')
        self.assertContains(home, 'kilimanjaro-snow-1920.webp')
        page = self.client.get(reverse('main_app:credits'))
        self.assertContains(page, 'Chris 73')
        self.assertContains(page, 'CC BY-SA 4.0')
