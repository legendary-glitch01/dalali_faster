import json
import uuid
from decimal import Decimal, InvalidOperation

from django.views import View
from django.http import JsonResponse


class InitiatePaymentAPIView(View):
    def post(self, request, *args, **kwargs):
        try:
            payload = json.loads(request.body.decode('utf-8')) if request.body else {}
        except json.JSONDecodeError:
            payload = {}

        amount = payload.get('amount', 0)
        buyer_name = (payload.get('buyerName') or '').strip()
        email = (payload.get('email') or '').strip()
        note = (payload.get('note') or '').strip()

        try:
            amount_value = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            return JsonResponse({'success': False, 'error': 'Invalid amount.'}, status=400)

        if amount_value <= 0:
            return JsonResponse({'success': False, 'error': 'Amount must be greater than zero.'}, status=400)

        if not buyer_name or '@' not in email:
            return JsonResponse({'success': False, 'error': 'Please provide a valid buyer name and email.'}, status=400)

        transaction_id = str(uuid.uuid4())
        request.session['checkout_draft'] = {
            'amount': str(amount_value),
            'buyer_name': buyer_name,
            'email': email,
            'note': note,
            'status': 'draft',
            'transaction_id': transaction_id,
        }
        request.session.modified = True

        return JsonResponse({
            'success': True,
            'message': 'Checkout draft secured and forwarded to the payments flow.',
            'transaction_id': transaction_id,
            'amount': str(amount_value),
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
 