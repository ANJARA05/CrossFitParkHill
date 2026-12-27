from django.contrib import messages
from django.shortcuts import redirect, render

from classes.models import GymClass
from membership_plans.models import MembershipPlan
from trainers.models import Trainer

from .forms import ContactForm


def home(request):
    """Public landing page for CrossFit Park Hill."""
    context = {
        'class_count': GymClass.objects.filter(is_active=True).count(),
        'trainer_count': Trainer.objects.filter(is_active=True).count(),
        'plan_count': MembershipPlan.objects.filter(is_active=True).count(),
    }
    return render(request, 'core/home.html', context)


def about(request):
    """Public About page."""
    return render(request, 'core/about.html')


def contact(request):
    """Public Contact page with validated inquiry form."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for reaching out. Your message has been received.')
            return redirect('core:contact')
        messages.error(request, 'Please correct the errors below and try again.')
    else:
        form = ContactForm()

    return render(request, 'core/contact.html', {'form': form})
