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
