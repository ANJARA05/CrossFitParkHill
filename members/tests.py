from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import MemberProfile


class MembersTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='member1', password='Password!123')

    def test_profile_requires_login(self):
        res = self.client.get(reverse('members:profile'))
        self.assertRedirects(res, f"{reverse('accounts:login')}?next={reverse('members:profile')}")

    def test_profile_update_valid_and_invalid_phone(self):
        self.client.force_login(self.user)
        bad = self.client.post(reverse('members:profile'), {'phone': 'abc', 'emergency_contact': 'Mom'})
        self.assertEqual(bad.status_code, 200)
        self.assertIn('phone', bad.context['form'].errors)

        ok = self.client.post(
            reverse('members:profile'),
            {'phone': '(555) 987-6543', 'emergency_contact': 'Pat Rivera (555) 111-2222'},
            follow=True,
        )
        self.assertEqual(ok.status_code, 200)
        profile = MemberProfile.objects.get(user=self.user)
        self.assertEqual(profile.phone, '(555) 987-6543')
        self.assertIn('member1', str(profile))

    def test_member_profile_registered_in_admin(self):
        self.assertIn(MemberProfile, admin.site._registry)
