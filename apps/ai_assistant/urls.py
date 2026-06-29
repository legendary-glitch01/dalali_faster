from django.urls import path
from . import views

app_name = 'ai_assistant'

urlpatterns = [
    path('chat/', views.AIChatView.as_view(), name='chat'),
    path('generate-listing/', views.GenerateListingView.as_view(), name='generate_listing'),
    path('price-estimate/', views.PriceEstimateView.as_view(), name='price_estimate'),
]
