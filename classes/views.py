from django.db.models import Count, Q
from django.shortcuts import render

from reservations.models import Reservation

from .models import GymClass

WEEKDAY_ORDER = {
    'Monday': 0,
    'Tuesday': 1,
    'Wednesday': 2,
    'Thursday': 3,
    'Friday': 4,
    'Saturday': 5,
    'Sunday': 6,
}


def class_list(request):
    """Public Class Timetable page showing active classes ordered Monday to Sunday."""
    classes_qs = (
        GymClass.objects.filter(is_active=True)
        .select_related('trainer')
        .annotate(
            confirmed_count=Count(
                'reservations',
                filter=Q(reservations__status=Reservation.STATUS_CONFIRMED),
            )
        )
    )
    classes = list(classes_qs)
    classes.sort(key=lambda c: (WEEKDAY_ORDER.get(c.day_of_week, 7), c.start_time, c.title.lower()))
    for gym_class in classes:
        gym_class.available_seats = max(gym_class.capacity - gym_class.confirmed_count, 0)

    return render(request, 'classes/list.html', {'classes': classes})
