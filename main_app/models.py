from django.db import models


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
