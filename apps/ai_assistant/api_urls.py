from django.urls import path
from . import views

urlpatterns = [
    path('chat/', views.AIChatView.as_view(), name='api_chat'),
    path('generate-listing/', views.GenerateListingView.as_view(), name='api_generate_listing'),
    path('price-estimate/', views.PriceEstimateView.as_view(), name='api_price_estimate'),
]