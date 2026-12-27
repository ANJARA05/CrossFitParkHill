from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import AttendanceRecord


@login_required
def attendance_list(request):
    """Protected view listing only the signed-in user's attendance records."""
    records = (
        AttendanceRecord.objects.filter(member=request.user)
        .select_related('gym_class')
    )
    return render(request, 'attendance/list.html', {'records': records})
