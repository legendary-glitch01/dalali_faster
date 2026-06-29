import uuid
from django.db import models
from django.conf import settings

class AIConversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=255, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    conversation_type = models.CharField(max_length=100, default='general')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Conversation {self.session_id}"

class AIMessage(models.Model):
    ROLE_CHOICES = [('user','user'), ('assistant','assistant'), ('system','system')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(AIConversation, related_name='messages', on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='assistant')
    content = models.TextField()
    model_used = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role}: {self.content[:60]}"

class AIGeneratedListing(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dalali = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    input_keywords = models.TextField(blank=True)
    input_language = models.CharField(max_length=10, default='sw')
    generated_title = models.CharField(max_length=255, blank=True)
    generated_description = models.TextField(blank=True)
    suggested_price_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    suggested_price_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    suggested_location = models.CharField(max_length=255, blank=True)
    suggested_features = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.generated_title or str(self.id)

class AIPriceEstimate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing_id = models.UUIDField(null=True, blank=True)
    comparable_listings = models.JSONField(default=list, blank=True)
    comparable_count = models.IntegerField(default=0)
    estimated_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_range_low = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_range_high = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    confidence_score = models.IntegerField(default=0)
    average_price_in_area = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Estimate {self.estimated_price} (confidence {self.confidence_score})"
