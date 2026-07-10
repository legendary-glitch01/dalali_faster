from django.db import models
from django.conf import settings


class UserRole(models.Model):
    ROLE_CHOICES = [
        ('dalali', 'Dalali'),
        ('client', 'Client'),
        ('enterprise', 'Enterprise'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dalali_role')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    agency_name = models.CharField(max_length=255, blank=True)
    company_name = models.CharField(max_length=255, blank=True)
    property_type = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    region = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} ({self.role})'


class Feedback(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    region = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedback'

    def __str__(self):
        region_text = f' ({self.region})' if self.region else ''
        return f'{self.name}{region_text} — {self.submitted_at:%Y-%m-%d}'
