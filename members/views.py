from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import MemberProfileForm
from .models import MemberProfile


@login_required
def profile_view(request):
    """Protected view showing and updating the signed-in member's profile."""
    profile, _ = MemberProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = MemberProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your member profile has been updated.')
            return redirect('members:profile')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = MemberProfileForm(instance=profile)

    return render(request, 'members/profile.html', {'profile': profile, 'form': form})
