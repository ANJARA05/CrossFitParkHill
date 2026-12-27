import re

from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse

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
        for name in ('core:home', 'core:about', 'core:contact'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, 'base.html')
            self.assertContains(response, 'css/styles.css')
            self.assertContains(response, 'js/main.js')
            self.assertContains(response, 'CrossFit')
            self.assertContains(response, 'navToggle')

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
        for route_name in ('core:home', 'core:about', 'core:contact', 'classes:list', 'membership_plans:list', 'trainers:list'):
            page = self.client.get(reverse(route_name))
            self.assertEqual(page.status_code, 200)
            for href in href_pattern.findall(page.content.decode()):
                if href.startswith('/static/') or href.startswith('/media/'):
                    continue
                if href in checked:
                    continue
                checked.add(href)
                target = self.client.get(href)
                self.assertIn(target.status_code, (200, 302), f'Broken link {href} -> {target.status_code}')

    def test_unknown_route_returns_404(self):
        response = self.client.get('/this-route-does-not-exist/')
        self.assertEqual(response.status_code, 404)
