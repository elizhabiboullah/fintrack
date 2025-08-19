from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    CURRENCY_CHOICES = [
        ('MYR', 'Malaysian Ringgit'),
        ('EUR', 'Euro'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=150, blank=True)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')

    def __str__(self) -> str:
        return self.display_name or self.user.get_username()
