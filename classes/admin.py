from django.contrib import admin

from .models import GymClass


@admin.register(GymClass)
class GymClassAdmin(admin.ModelAdmin):
    list_display = ('title', 'day_of_week', 'start_time', 'trainer', 'capacity', 'is_active')
    list_filter = ('day_of_week', 'is_active')
    search_fields = ('title', 'description', 'trainer__full_name')
