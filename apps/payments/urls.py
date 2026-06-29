from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('initiate-viewing/', views.InitiateViewingFeeView.as_view(), name='initiate_viewing'),
    path('callback/<str:provider>/', views.PaymentCallbackView.as_view(), name='callback'),
    path('subscribe/', views.SubscriptionView.as_view(), name='subscribe'),
    path('escrow/<uuid:escrow_id>/confirm/', views.ConfirmSiteVisitView.as_view(), name='confirm_visit'),
    path('escrow/<uuid:escrow_id>/dispute/', views.DisputeEscrowView.as_view(), name='dispute_escrow'),
    path('transactions/', views.MyTransactionsView.as_view(), name='transactions'),
    path('escrows/', views.MyEscrowsView.as_view(), name='escrows'),
    path('wallet/', views.WalletView.as_view(), name='wallet'),
]