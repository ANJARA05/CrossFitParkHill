from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from attendance.models import AttendanceRecord
from classes.models import GymClass
from core.models import ContactMessage
from members.models import MemberProfile
from membership_plans.models import MembershipPlan
from reservations.models import Reservation
from trainers.models import Trainer

User = get_user_model()


@login_required
def overview(request):
    """Staff-only overview dashboard for gym administration."""
    if not request.user.is_staff:
        raise PermissionDenied('Staff access is required to view the administration overview.')

    context = {
        'stats': [
            {'label': 'Total Users', 'value': User.objects.count()},
            {'label': 'Member Profiles', 'value': MemberProfile.objects.count()},
            {'label': 'Trainers', 'value': Trainer.objects.count()},
            {'label': 'Membership Plans', 'value': MembershipPlan.objects.count()},
            {'label': 'Classes', 'value': GymClass.objects.count()},
            {'label': 'Reservations', 'value': Reservation.objects.count()},
            {'label': 'Attendance Records', 'value': AttendanceRecord.objects.count()},
            {'label': 'Open Inquiries', 'value': ContactMessage.objects.filter(is_resolved=False).count()},
        ],
        'recent_messages': ContactMessage.objects.all()[:5],
    }
    return render(request, 'administration/overview.html', context)
