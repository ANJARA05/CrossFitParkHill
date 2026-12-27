from django.contrib import admin

from .models import AttendanceRecord


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('member', 'gym_class', 'attended_on', 'status', 'recorded_at')
    list_filter = ('status', 'attended_on')
    search_fields = ('member__username', 'gym_class__title')
