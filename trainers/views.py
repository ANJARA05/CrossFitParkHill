from django.shortcuts import render

from .models import Trainer


def trainer_list(request):
    """Public list of active trainers."""
    trainers = Trainer.objects.filter(is_active=True)
    return render(request, 'trainers/list.html', {'trainers': trainers})
