from django.contrib import admin
from django.urls import path, include  # <-- MAKE SURE THIS LINE IS EXACTLY LIKE THIS
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),  # Note: make sure it says admin.site.urls here too!
    path('', include('main_app.urls')),
    
    # Feature apps
    path('listings/', include('apps.listings.urls', namespace='listings')),
    path('api/v1/', include('apps.listings.api_urls')),
    path('ai/', include('apps.ai_assistant.urls', namespace='ai_assistant')),
    path('api/v1/ai/', include('apps.ai_assistant.api_urls')),
    path('api/v1/payments/', include('apps.payments.api_urls')),
    path('payments/', include('apps.payments.urls', namespace='payments')),
    path('accounts/', include('django.contrib.auth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)