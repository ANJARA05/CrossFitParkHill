from django.conf import settings
from django.db import models

from classes.models import GymClass


class AttendanceRecord(models.Model):
    """Minimal attendance tracking record."""

    STATUS_PRESENT = 'present'
    STATUS_ABSENT = 'absent'
    STATUS_EXCUSED = 'excused'
    STATUS_CHOICES = [
        (STATUS_PRESENT, 'Present'),
        (STATUS_ABSENT, 'Absent'),
        (STATUS_EXCUSED, 'Excused'),
    ]

    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    gym_class = models.ForeignKey(
        GymClass,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    attended_on = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PRESENT)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attended_on', '-recorded_at']

    def __str__(self):
        return f'{self.member.username} - {self.gym_class.title} ({self.attended_on}: {self.status})'
