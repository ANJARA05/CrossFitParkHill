from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from classes.models import GymClass
from classes.views import WEEKDAY_ORDER
from membership_plans.models import MembershipPlan
from reservations.models import Reservation
from trainers.models import Trainer

from .forms import ContactForm

FITNESS_PROGRAMS = [
    {
        'slug': 'strength-training',
        'name': 'Strength Training',
        'category': 'Strength & Power',
        'description': (
            'Structured resistance training focused on barbell, dumbbell, and bodyweight '
            'movements to build foundational strength and joint stability.'
        ),
        'suitable_for': 'Beginners through experienced athletes looking to build strength progressively.',
        'keywords': ('strength', 'lift', 'barbell', 'power', 'olympic', 'weightlifting'),
    },
    {
        'slug': 'cardio-training',
        'name': 'Cardio Training',
        'category': 'Endurance',
        'description': (
            'Interval and aerobic conditioning workouts designed to improve cardiovascular '
            'capacity, pacing, and overall stamina.'
        ),
        'suitable_for': 'All fitness levels with scalable pace, intervals, and movement options.',
        'keywords': ('cardio', 'endurance', 'metcon', 'sweat', 'conditioning', 'run', 'row'),
    },
    {
        'slug': 'crossfit-training',
        'name': 'CrossFit Training',
        'category': 'Mixed Modality',
        'description': (
            'Coach-led workouts combining gymnastics, weightlifting, and metabolic conditioning '
            'scaled to each member’s current ability.'
        ),
        'suitable_for': 'Members who enjoy varied, group-based functional workouts.',
        'keywords': ('crossfit', 'wod', 'metcon', 'mixed'),
    },
    {
        'slug': 'personal-training',
        'name': 'Personal Training',
        'category': '1-on-1 Coaching',
        'description': (
            'Individualized coaching sessions tailored around personal goals, movement mechanics, '
            'and flexible scheduling.'
        ),
        'suitable_for': 'Beginners wanting guided onboarding or athletes targeting specific goals.',
        'keywords': ('personal', 'private', '1-on-1', 'one-on-one', 'coaching'),
    },
    {
        'slug': 'functional-fitness',
        'name': 'Functional Fitness',
        'category': 'Movement & Mobility',
        'description': (
            'Everyday movement training that supports balance, core control, coordination, '
            'and sustainable mobility.'
        ),
        'suitable_for': 'All adults seeking practical strength and improved daily movement.',
        'keywords': ('functional', 'mobility', 'core', 'movement', 'foundation', 'flexibility'),
    },
    {
        'slug': 'weight-management',
        'name': 'Weight Management',
        'category': 'Consistency & Conditioning',
        'description': (
            'Balanced conditioning and strength sessions designed to support consistent exercise '
            'habits and healthy body composition.'
        ),
        'suitable_for': 'Members focused on building a sustainable weekly training routine.',
        'keywords': ('weight', 'fat', 'metabolic', 'burn', 'sweat', 'fitness', 'wellness'),
    },
]


def _sort_classes_chronologically(queryset):
    """Order recurring weekly classes Monday -> Sunday, then start_time and title."""
    classes = list(queryset)
    classes.sort(key=lambda c: (WEEKDAY_ORDER.get(c.day_of_week, 7), c.start_time, c.title.lower()))
    return classes


def _matches_keywords(text, keywords):
    lowered = (text or '').lower()
    return any(keyword in lowered for keyword in keywords)


def home(request):
    """Public landing page for CrossFit Park Hill."""
    active_classes_qs = (
        GymClass.objects.filter(is_active=True)
        .select_related('trainer')
        .annotate(
            confirmed_count=Count(
                'reservations',
                filter=Q(reservations__status=Reservation.STATUS_CONFIRMED),
            )
        )
    )
    ordered_classes = _sort_classes_chronologically(active_classes_qs)
    for gym_class in ordered_classes:
        gym_class.available_seats = max(gym_class.capacity - gym_class.confirmed_count, 0)

    context = {
        'class_count': len(ordered_classes),
        'trainer_count': Trainer.objects.filter(is_active=True).count(),
        'plan_count': MembershipPlan.objects.filter(is_active=True).count(),
        'program_highlights': FITNESS_PROGRAMS[:6],
        'featured_trainers': Trainer.objects.filter(is_active=True)[:3],
        'featured_plans': MembershipPlan.objects.filter(is_active=True)[:3],
        'timetable_preview': ordered_classes[:4],
    }
    return render(request, 'core/home.html', context)


def about(request):
    """Public About page."""
    return render(request, 'core/about.html')


def programs(request):
    """Public Fitness Programs page using existing Trainer and GymClass ORM records."""
    active_trainers = list(Trainer.objects.filter(is_active=True))
    active_classes = _sort_classes_chronologically(
        GymClass.objects.filter(is_active=True).select_related('trainer')
    )

    program_items = []
    for item in FITNESS_PROGRAMS:
        keywords = item['keywords']
        related_trainers = [
            trainer
            for trainer in active_trainers
            if _matches_keywords(f'{trainer.specialty} {trainer.bio}', keywords)
        ]
        related_classes = [
            gym_class
            for gym_class in active_classes
            if _matches_keywords(f'{gym_class.title} {gym_class.description}', keywords)
        ]
        program_items.append(
            {
                'slug': item['slug'],
                'name': item['name'],
                'category': item['category'],
                'description': item['description'],
                'suitable_for': item['suitable_for'],
                'related_trainers': related_trainers,
                'related_classes': related_classes,
            }
        )

    context = {
        'programs': program_items,
        'has_trainers': bool(active_trainers),
        'has_classes': bool(active_classes),
    }
    return render(request, 'core/programs.html', context)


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
