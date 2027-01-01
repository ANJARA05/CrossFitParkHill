from django.shortcuts import render

from .models import MembershipPlan


def plan_list(request):
    """Public Membership page displaying active membership plans."""
    plans = MembershipPlan.objects.filter(is_active=True)
    return render(request, 'membership_plans/list.html', {'plans': plans})
