from django.contrib import admin
from .models import AIConversation, AIMessage, AIGeneratedListing, AIPriceEstimate


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ('session_id', 'user', 'conversation_type', 'created_at')
    search_fields = ('session_id', 'user__username')
    list_filter = ('conversation_type', 'created_at')


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'role', 'model_used', 'created_at')
    search_fields = ('content', 'model_used')
    list_filter = ('role', 'created_at')
    raw_id_fields = ('conversation',)


@admin.register(AIGeneratedListing)
class AIGeneratedListingAdmin(admin.ModelAdmin):
    list_display = ('generated_title', 'dalali', 'created_at')
    search_fields = ('generated_title', 'input_keywords', 'generated_description')
    readonly_fields = ('suggested_features',)


@admin.register(AIPriceEstimate)
class AIPriceEstimateAdmin(admin.ModelAdmin):
    list_display = ('listing_id', 'estimated_price', 'confidence_score', 'created_at')
    search_fields = ('listing_id',)
    readonly_fields = ('comparable_listings', 'average_price_in_area')
