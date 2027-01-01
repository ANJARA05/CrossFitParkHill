from decimal import Decimal
import datetime
import re

from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse

from classes.models import GymClass
from membership_plans.models import MembershipPlan
from trainers.models import Trainer

from .forms import ContactForm
from .models import ContactMessage


class CorePagesAndContactTests(TestCase):
    def test_project_has_exactly_nine_local_apps(self):
        local_apps = [app for app in settings.INSTALLED_APPS if not app.startswith('django.')]
        expected = [
            'core.apps.CoreConfig',
            'accounts.apps.AccountsConfig',
            'members.apps.MembersConfig',
            'trainers.apps.TrainersConfig',
            'membership_plans.apps.MembershipPlansConfig',
            'classes.apps.ClassesConfig',
            'reservations.apps.ReservationsConfig',
            'attendance.apps.AttendanceConfig',
            'administration.apps.AdministrationConfig',
        ]
        self.assertEqual(len(local_apps), 9)
        self.assertEqual(local_apps, expected)

    def test_sqlite_database_and_folders_configured(self):
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.sqlite3')
        self.assertTrue((settings.BASE_DIR / 'templates' / 'base.html').exists())
        self.assertTrue((settings.BASE_DIR / 'static').is_dir())
        self.assertTrue((settings.BASE_DIR / 'media').is_dir())
        self.assertIsNotNone(finders.find('css/styles.css'))
        self.assertIsNotNone(finders.find('js/main.js'))

    def test_core_pages_render_and_extend_base_template(self):
        for name in ('core:home', 'core:about', 'core:programs', 'core:contact'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'base.html')
            self.assertContains(response, 'css/styles.css')
            self.assertContains(response, 'js/main.js')
            self.assertContains(response, 'CrossFit')
            self.assertContains(response, 'navToggle')

    def test_navigation_includes_all_seven_public_pages(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        for label in ('Home', 'About', 'Fitness Programs', 'Class Timetable', 'Trainers', 'Membership', 'Contact'):
            self.assertContains(response, label)
        for route in ('core:home', 'core:about', 'core:programs', 'classes:list', 'trainers:list', 'membership_plans:list', 'core:contact'):
            self.assertContains(response, f'href="{reverse(route)}"')

    def test_home_page_displays_active_previews_and_hides_inactive(self):
        active_trainer = Trainer.objects.create(full_name='Jordan Coach', specialty='Strength', email='j@example.com')
        Trainer.objects.create(full_name='Hidden Coach', specialty='Cardio', email='h@example.com', is_active=False)
        MembershipPlan.objects.create(name='Monthly Active', description='Active plan.', price=Decimal('100.00'))
        MembershipPlan.objects.create(name='Hidden Plan', description='Inactive.', price=Decimal('50.00'), is_active=False)
        GymClass.objects.create(
            title='Active Strength',
            trainer=active_trainer,
            day_of_week='Monday',
            start_time=datetime.time(7, 0),
        )
        GymClass.objects.create(
            title='Inactive Class',
            day_of_week='Tuesday',
            start_time=datetime.time(8, 0),
            is_active=False,
        )

        res = self.client.get(reverse('core:home'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Jordan Coach')
        self.assertNotContains(res, 'Hidden Coach')
        self.assertContains(res, 'Monthly Active')
        self.assertNotContains(res, 'Hidden Plan')
        self.assertContains(res, 'Active Strength')
        self.assertNotContains(res, 'Inactive Class')

    def test_programs_page_lists_six_programs_and_links_active_records(self):
        trainer = Trainer.objects.create(full_name='Alex Strength', specialty='Strength Training', email='alex@example.com')
        Trainer.objects.create(full_name='Inactive Trainer', specialty='Strength', email='inact@example.com', is_active=False)
        GymClass.objects.create(
            title='Power Strength Session',
            trainer=trainer,
            day_of_week='Wednesday',
            start_time=datetime.time(18, 0),
        )
        GymClass.objects.create(
            title='Retired Strength Session',
            day_of_week='Thursday',
            start_time=datetime.time(18, 0),
            is_active=False,
        )

        res = self.client.get(reverse('core:programs'))
        self.assertEqual(res.status_code, 200)
        for program_name in (
            'Strength Training',
            'Cardio Training',
            'CrossFit Training',
            'Personal Training',
            'Functional Fitness',
            'Weight Management',
        ):
            self.assertContains(res, program_name)
        self.assertContains(res, 'Alex Strength')
        self.assertNotContains(res, 'Inactive Trainer')
        self.assertContains(res, 'Power Strength Session')
        self.assertNotContains(res, 'Retired Strength Session')

    def test_contact_page_marks_placeholders_clearly(self):
        res = self.client.get(reverse('core:contact'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'placeholder')

    def test_contact_form_valid_submission_saves_message(self):
        response = self.client.post(
            reverse('core:contact'),
            {
                'name': 'Jordan Lee',
                'email': 'jordan@example.com',
                'subject': 'Trial class inquiry',
                'message': 'I would love to visit this week for a beginner class.',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg = ContactMessage.objects.first()
        self.assertEqual(msg.email, 'jordan@example.com')
        self.assertEqual(str(msg), 'Trial class inquiry (Jordan Lee)')
        self.assertContains(response, 'Thank you for reaching out')

    def test_contact_form_empty_submission_shows_errors(self):
        response = self.client.post(reverse('core:contact'), {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        form = response.context['form']
        self.assertFalse(form.is_valid())
        for field in ('name', 'email', 'subject', 'message'):
            self.assertIn(field, form.errors)

    def test_contact_form_invalid_email_and_short_values(self):
        form = ContactForm(
            data={
                'name': 'A',
                'email': 'not-an-email',
                'subject': 'Hi',
                'message': 'Short',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('name', form.errors)
        self.assertIn('email', form.errors)
        self.assertIn('subject', form.errors)
        self.assertIn('message', form.errors)

    def test_contact_message_registered_in_admin(self):
        self.assertIn(ContactMessage, admin.site._registry)

    def test_all_internal_navigation_links_on_public_pages_work(self):
        href_pattern = re.compile(r'href="(/[^"]*)"')
        checked = set()
        for route_name in ('core:home', 'core:about', 'core:programs', 'core:contact', 'classes:list', 'membership_plans:list', 'trainers:list'):
            page = self.client.get(reverse(route_name))
            self.assertEqual(page.status_code, 200)
            for raw_href in href_pattern.findall(page.content.decode()):
                href = raw_href.split('#', 1)[0]
                if not href or href.startswith('/static/') or href.startswith('/media/'):
                    continue
                if href in checked:
                    continue
                checked.add(href)
                target = self.client.get(href)
                self.assertIn(target.status_code, (200, 302), f'Broken link {href} -> {target.status_code}')

    def test_unknown_route_returns_404(self):
        response = self.client.get('/this-route-does-not-exist/')
        self.assertEqual(response.status_code, 404)
