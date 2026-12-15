import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Listing(models.Model):
    CATEGORY_LAND = 'land'
    CATEGORY_STAY = 'stay'
    CATEGORY_CAR = 'car'
    CATEGORY_CHOICES = [
        (CATEGORY_LAND, 'Plots & land'),
        (CATEGORY_STAY, 'Stays & hotels'),
        (CATEGORY_CAR, 'Cars'),
    ]

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold / taken'),
        ('draft', 'Draft'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_LAND, db_index=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    region = models.CharField(max_length=120, blank=True)
    price = models.DecimalField(max_digits=14, decimal_places=2, default=0, help_text='Price in Tanzanian shillings. For stays, the price per night.')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='available')
    image_url = models.URLField(blank=True, help_text='Link to a photo of the plot, room or car.')
    contact_phone = models.CharField(max_length=30, blank=True, help_text='WhatsApp or phone number buyers can reach.')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        if self.region:
            return f'{self.title} ({self.region})'
        return self.title

    @property
    def price_suffix(self):
        return ' / night' if self.category == self.CATEGORY_STAY else ''

    @property
    def whatsapp_number(self):
        digits = ''.join(ch for ch in self.contact_phone if ch.isdigit())
        if digits.startswith('0'):
            digits = '255' + digits[1:]
        return digits
