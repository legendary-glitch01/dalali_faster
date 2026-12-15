from django.views import View
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json

PLAN_OPTIONS = [
    {
        'name': 'Local Tanzania',
        'price': 'TSh 60,000 / month',
        'description': 'Perfect for local visibility, trusted listings, and everyday deal flow.',
        'badge': 'Best for local reach',
        'features': ['Verified local listings', '24/7 AI concierge', 'Priority local leads'],
    },
    {
        'name': 'Pan-Africa',
        'price': 'TSh 180,000 / month',
        'description': 'Expand across borders with cross-country matching and multilingual support.',
        'badge': 'Most popular',
        'features': ['Pan-African referrals', 'Regional translator support', 'Faster deal coordination'],
    },
    {
        'name': 'Global Dalali',
        'price': 'TSh 360,000 / month',
        'description': 'Unlock premium reach for international buyers, investors, and enterprise teams.',
        'badge': 'Premium growth',
        'features': ['Global buyer access', 'Priority concierge', 'Enterprise-ready payments'],
    },
]

# 1. Matches line 7 in your urls.py
class InitiateViewingFeeView(View):
    def post(self, request, *args, **kwargs):
        return JsonResponse({'status': 'success', 'message': 'Viewing Fee Initiated'})

    def get(self, request, *args, **kwargs):
        return HttpResponse("Initiate Viewing Page")

# 2. Matches the callback line in your urls.py
@method_decorator(csrf_exempt, name='dispatch')
class PaymentCallbackView(View):
    def post(self, request, provider, *args, **kwargs):
        return HttpResponse("OK", status=200)

# 3. Extra views to prevent future errors
class InitiatePaymentView(View):
    def post(self, request, *args, **kwargs):
        return JsonResponse({'status': 'success'})

class ConfirmSiteVisitView(View):
    def post(self, request, escrow_id, *args, **kwargs):
        return JsonResponse({'status': 'success'})

class DisputeEscrowView(View):
    def post(self, request, escrow_id, *args, **kwargs):
        return JsonResponse({'status': 'success', 'escrow_id': str(escrow_id), 'action': 'dispute'})

class MyTransactionsView(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({'status': 'success', 'transactions': []})

class MyEscrowsView(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({'status': 'success', 'escrows': []})


class SubscriptionView(View):
    def get(self, request, *args, **kwargs):
        return render(request, 'payments/subscribe.html', {
            'plans': PLAN_OPTIONS,
            'selected_provider': 'Visa',
            'selected_tier': 'Local Tanzania',
            'subscription_message': None,
        })

    def post(self, request, *args, **kwargs):
        provider = request.POST.get('payment_provider', 'Visa')
        tier = request.POST.get('subscription_tier', 'Local Tanzania')
        selected_plan = next((plan for plan in PLAN_OPTIONS if plan['name'] == tier), PLAN_OPTIONS[0])
        return render(request, 'payments/subscribe.html', {
            'plans': PLAN_OPTIONS,
            'subscription_message': f'Your premium checkout request for the {tier} plan is ready. We will confirm your access via {provider} shortly.',
            'selected_provider': provider,
            'selected_tier': tier,
            'selected_plan': selected_plan,
        })


class WalletView(View):
    def get(self, request, *args, **kwargs):
        context = {
            'balance': 0,
            'pending_payments': [],
            'current_tier': 'Free Access',
        }
        return render(request, 'payments/wallet.html', context)