from django.db.models import Prefetch
from django.shortcuts import render

from classes.models import GymClass

from .models import Trainer


def trainer_list(request):
    """Public list of active trainers with their active classes."""
    active_classes = GymClass.objects.filter(is_active=True).order_by('start_time', 'title')
    trainers = Trainer.objects.filter(is_active=True).prefetch_related(
        Prefetch('classes', queryset=active_classes, to_attr='active_classes')
    )
    return render(request, 'trainers/list.html', {'trainers': trainers})
