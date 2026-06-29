from django.contrib import admin

from .models import Feedback

# Keep this admin file light for main_app pages.
# Do not register the built-in User model here because Django already registers it.

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'region', 'email', 'submitted_at')
    search_fields = ('name', 'email', 'region', 'message')
    list_filter = ('submitted_at',)
