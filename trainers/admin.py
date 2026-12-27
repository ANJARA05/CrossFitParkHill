from django.contrib import admin

from .models import Trainer


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'specialty', 'email', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('full_name', 'specialty', 'email')
