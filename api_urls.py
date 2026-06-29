from django.urls import path
from apps.ai_assistant import views as ai_views

urlpatterns = [
    path('chat/', ai_views.AIChatView.as_view(), name='api_chat'),
    path('generate-listing/', ai_views.GenerateListingView.as_view(), name='api_generate_listing'),
    path('price-estimate/', ai_views.PriceEstimateView.as_view(), name='api_price_estimate'),
]
