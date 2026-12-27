from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from core.models import ContactMessage


class AdministrationTests(TestCase):
    def setUp(self):
        self.member = User.objects.create_user(username='regular_user', password='Password!123')
        self.staff = User.objects.create_user(username='staff_user', password='Password!123', is_staff=True)
        ContactMessage.objects.create(
            name='Dana Kim',
            email='dana@example.com',
            subject='Schedule Question',
            message='Do you offer Saturday drop-in sessions?',
        )

    def test_anonymous_redirected_to_login(self):
        res = self.client.get(reverse('administration:overview'))
        self.assertRedirects(res, f"{reverse('accounts:login')}?next={reverse('administration:overview')}")

    def test_non_staff_member_forbidden(self):
        self.client.force_login(self.member)
        res = self.client.get(reverse('administration:overview'))
        self.assertEqual(res.status_code, 403)
        self.assertTemplateUsed(res, '403.html')

    def test_staff_user_can_access_overview(self):
        self.client.force_login(self.staff)
        res = self.client.get(reverse('administration:overview'))
        self.assertEqual(res.status_code, 200)
        self.assertTemplateUsed(res, 'administration/overview.html')
        self.assertContains(res, 'Schedule Question')
        self.assertContains(res, 'Open Inquiries')
