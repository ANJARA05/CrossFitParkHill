from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Reservation


@login_required
def reservation_list(request):
    """Protected view listing only the signed-in user's reservations."""
    reservations = (
        Reservation.objects.filter(member=request.user)
        .select_related('gym_class', 'gym_class__trainer')
    )
    return render(request, 'reservations/list.html', {'reservations': reservations})
