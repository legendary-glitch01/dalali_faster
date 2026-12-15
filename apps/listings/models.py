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
    is_sample = models.BooleanField(default=False, help_text='A demo listing that shows how the site works, not a real offer.')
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
        return whatsapp_digits(self.contact_phone)

    @property
    def gallery(self):
        """Uploaded photos in order. Uses the prefetch cache when the view prefetched them."""
        return list(self.photos.all())

    @property
    def cover_url(self):
        photos = self.gallery
        if photos:
            return photos[0].url
        return self.image_url

    @property
    def directions_url(self):
        from urllib.parse import quote
        place = ', '.join(part for part in [self.region, 'Tanzania'] if part)
        return f'https://www.google.com/maps/dir/?api=1&destination={quote(place)}'


def whatsapp_digits(phone):
    """Turn a Tanzanian phone number into the digits wa.me expects (0712… becomes 255712…)."""
    digits = ''.join(ch for ch in (phone or '') if ch.isdigit())
    if digits.startswith('0'):
        digits = '255' + digits[1:]
    return digits


class ListingPhoto(models.Model):
    """A photo the seller uploaded, stored in the database as a resized WebP.

    Render's free plan wipes uploaded files on every deploy, so the bytes live
    in Postgres. Move to S3 or similar once there are many photos.
    """
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='photos')
    data = models.BinaryField()
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    position = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['position', 'created_at']

    def __str__(self):
        return f'Photo {self.position + 1} of {self.listing}'

    @property
    def url(self):
        from django.urls import reverse
        return reverse('listings:photo', args=[self.pk])


class PickupRequest(models.Model):
    """A buyer asking for a ride to see a plot, stay or car."""
    STATUS_CHOICES = [
        ('new', 'New'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled'),
    ]

    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='pickups')
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='pickup_requests')
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    pickup_place = models.CharField(max_length=200, help_text='Where should the driver meet you?')
    pickup_time = models.DateTimeField()
    passengers = models.PositiveSmallIntegerField(default=1)
    note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Pickup for {self.name} to {self.listing.title}'

    @property
    def whatsapp_number(self):
        return whatsapp_digits(self.phone)
