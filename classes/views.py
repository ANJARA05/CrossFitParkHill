from django.shortcuts import render

from .models import GymClass


def class_list(request):
    """Public list of active gym classes."""
    classes = GymClass.objects.filter(is_active=True).select_related('trainer')
    return render(request, 'classes/list.html', {'classes': classes})
