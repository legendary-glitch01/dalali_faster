from django.views import View
from django.http import JsonResponse

class InitiatePaymentAPIView(View):
    def post(self, request, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'message': 'Payment initiation placeholder.'
        })

class VerifyPaymentAPIView(View):
    def get(self, request, transaction_id, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'transaction_id': transaction_id,
            'status': 'unknown'
        })

class ConfirmEscrowAPIView(View):
    def post(self, request, escrow_id, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'escrow_id': str(escrow_id),
            'status': 'confirmed'
        })

class WalletBalanceAPIView(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'balance': 0,
            'currency': 'TZS'
        })

class WalletTransactionsAPIView(View):
    def get(self, request, *args, **kwargs):
        return JsonResponse({
            'success': True,
            'transactions': []
        })
 