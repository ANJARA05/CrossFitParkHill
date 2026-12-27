from django.contrib import admin

from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('member', 'gym_class', 'reserved_for_date', 'status', 'created_at')
    list_filter = ('status', 'reserved_for_date')
    search_fields = ('member__username', 'gym_class__title')
