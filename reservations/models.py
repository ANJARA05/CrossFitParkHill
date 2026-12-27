from django.conf import settings
from django.db import models

from classes.models import GymClass


class Reservation(models.Model):
    """Minimal reservation record linking a member and a class."""

    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    gym_class = models.ForeignKey(
        GymClass,
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    reserved_for_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-reserved_for_date', '-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['member', 'gym_class', 'reserved_for_date'],
                name='unique_member_class_date_reservation',
            )
        ]

    def __str__(self):
        return f'{self.member.username} - {self.gym_class.title} ({self.reserved_for_date})'
