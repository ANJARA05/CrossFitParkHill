from django.db import models

from trainers.models import Trainer


class GymClass(models.Model):
    """Minimal scheduled class definition."""

    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
        ('Sunday', 'Sunday'),
    ]

    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='classes',
    )
    day_of_week = models.CharField(max_length=12, choices=DAY_CHOICES)
    start_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    capacity = models.PositiveIntegerField(default=16)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Gym Class'
        verbose_name_plural = 'Gym Classes'
        ordering = ['day_of_week', 'start_time', 'title']

    def __str__(self):
        return f'{self.title} ({self.day_of_week} {self.start_time.strftime("%H:%M")})'
