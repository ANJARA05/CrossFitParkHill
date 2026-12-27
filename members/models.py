from django.conf import settings
from django.db import models


class MemberProfile(models.Model):
    """Minimal member profile linked to Django's built-in User model."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='member_profile',
    )
    phone = models.CharField(max_length=25, blank=True)
    emergency_contact = models.CharField(max_length=120, blank=True)
    joined_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f'Member: {self.user.get_full_name() or self.user.username}'
