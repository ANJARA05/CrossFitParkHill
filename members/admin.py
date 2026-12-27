from django.contrib import admin

from .models import MemberProfile


@admin.register(MemberProfile)
class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'joined_date', 'is_active')
    list_filter = ('is_active', 'joined_date')
    search_fields = ('user__username', 'user__email', 'phone')
