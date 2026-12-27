from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from attendance.models import AttendanceRecord
from members.models import MemberProfile
from reservations.models import Reservation

from .forms import StyledAuthenticationForm, UserRegistrationForm


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True


def register(request):
    """Registers a new user account and creates an initial member profile."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            MemberProfile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, 'Welcome to CrossFit Park Hill! Your account has been created.')
            return redirect('accounts:dashboard')
        messages.error(request, 'Please correct the errors below to create your account.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


@require_POST
def logout_view(request):
    """Logs out the authenticated user via POST."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('core:home')


@login_required
def dashboard(request):
    """Protected member dashboard."""
    profile, _ = MemberProfile.objects.get_or_create(user=request.user)
    context = {
        'profile': profile,
        'reservation_count': Reservation.objects.filter(member=request.user).count(),
        'attendance_count': AttendanceRecord.objects.filter(member=request.user).count(),
    }
    return render(request, 'accounts/dashboard.html', context)
