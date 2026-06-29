from django.urls import path
from . import api_views

app_name = 'payments_api'

urlpatterns = [
    path('initiate/', api_views.InitiatePaymentAPIView.as_view(), name='api_initiate'),
    path('verify/<str:transaction_id>/', api_views.VerifyPaymentAPIView.as_view(), name='api_verify'),
    path('escrow/<uuid:escrow_id>/confirm/', api_views.ConfirmEscrowAPIView.as_view(), name='api_confirm_escrow'),
    path('wallet/balance/', api_views.WalletBalanceAPIView.as_view(), name='api_wallet_balance'),
    path('wallet/transactions/', api_views.WalletTransactionsAPIView.as_view(), name='api_wallet_transactions'),
]
