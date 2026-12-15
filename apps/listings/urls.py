from django.urls import path
from . import views

app_name = 'listings'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('search/', views.UdalaliSearchView.as_view(), name='search'),
    path('map/', views.MapView.as_view(), name='map'),
    path('category/<str:category>/', views.CategoryBrowseView.as_view(), name='category'),
    path('mine/', views.MyListingsView.as_view(), name='mine'),
    path('create/', views.ListingCreateView.as_view(), name='create'),
    path('<uuid:pk>/', views.ListingDetailView.as_view(), name='detail'),
    path('<uuid:pk>/edit/', views.ListingUpdateView.as_view(), name='update'),
    path('<uuid:pk>/delete/', views.ListingDeleteView.as_view(), name='delete'),
    path('<uuid:pk>/pickup/', views.PickupRequestView.as_view(), name='pickup'),
    path('photo/<int:pk>.webp', views.ListingPhotoView.as_view(), name='photo'),
    path('favorites/', views.MyFavoritesView.as_view(), name='favorites'),
    path('<uuid:listing_id>/favorite/', views.ToggleFavoriteView.as_view(), name='toggle_favorite'),
    path('<uuid:listing_id>/inquiry/', views.SendInquiryView.as_view(), name='send_inquiry'),
]
