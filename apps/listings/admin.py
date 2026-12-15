from django.contrib import admin
from .models import Listing, ListingPhoto, PickupRequest


class ListingPhotoInline(admin.TabularInline):
    model = ListingPhoto
    fields = ('position', 'width', 'height', 'created_at')
    readonly_fields = ('width', 'height', 'created_at')
    extra = 0


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'region', 'price', 'status', 'is_sample', 'owner', 'created_at')
    list_filter = ('category', 'status', 'is_sample', 'region')
    search_fields = ('title', 'description', 'region')
    inlines = [ListingPhotoInline]


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'listing', 'pickup_place', 'pickup_time', 'passengers', 'status', 'created_at')
    list_filter = ('status',)
    list_editable = ('status',)
    search_fields = ('name', 'phone', 'pickup_place', 'listing__title')
