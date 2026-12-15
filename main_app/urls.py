from django.urls import path
from . import views

app_name = 'main_app'

urlpatterns = [
    path('', views.index, name='index'),
    path('credits/', views.credits, name='credits'),
    path('auth/<slug:persona>/', views.persona_auth, name='persona_auth'),
    path('dashboard/<slug:persona>/', views.dashboard, name='dashboard'),
]
 
