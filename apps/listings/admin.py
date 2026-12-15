from django.contrib import admin
from .models import Listing


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'region', 'price', 'status', 'owner', 'created_at')
    list_filter = ('category', 'status', 'region')
    search_fields = ('title', 'description', 'region')
