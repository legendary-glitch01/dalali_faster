from django.urls import path
from . import api_views

urlpatterns = [
    path('listings/', api_views.ListingListAPIView.as_view(), name='listing_list'),
    path('listings/<uuid:pk>/', api_views.ListingDetailAPIView.as_view(), name='listing_detail'),
]
 
