from django.db import models


class MembershipPlan(models.Model):
    """Minimal membership plan record."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=30)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['price', 'name']

    def __str__(self):
        return f'{self.name} (${self.price})'
