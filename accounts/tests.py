from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from members.models import MemberProfile


class AccountsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='alex_member',
            email='alex@example.com',
            first_name='Alex',
            last_name='Rivera',
            password='StrongPassword!123',
        )

    def test_register_valid_user_creates_profile_and_logs_in(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'taylor_new',
                'first_name': 'Taylor',
                'last_name': 'Morgan',
                'email': 'taylor@example.com',
                'password1': 'GymStrength!2026',
                'password2': 'GymStrength!2026',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        new_user = User.objects.get(username='taylor_new')
        self.assertTrue(MemberProfile.objects.filter(user=new_user).exists())
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertTemplateUsed(response, 'accounts/dashboard.html')

    def test_register_invalid_empty_and_duplicate_email(self):
        empty_res = self.client.post(reverse('accounts:register'), {})
        self.assertEqual(empty_res.status_code, 200)
        self.assertFalse(empty_res.context['form'].is_valid())

        dup_res = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'another_alex',
                'first_name': 'Alex',
                'last_name': 'Two',
                'email': 'ALEX@example.com',
                'password1': 'GymStrength!2026',
                'password2': 'GymStrength!2026',
            },
        )
        self.assertEqual(dup_res.status_code, 200)
        self.assertIn('email', dup_res.context['form'].errors)

        mismatch_res = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'mismatch_user',
                'first_name': 'Sam',
                'last_name': 'Lee',
                'email': 'sam@example.com',
                'password1': 'GymStrength!2026',
                'password2': 'DifferentPass!99',
            },
        )
        self.assertEqual(mismatch_res.status_code, 200)
        self.assertIn('password2', mismatch_res.context['form'].errors)

    def test_login_valid_and_invalid_credentials(self):
        bad_res = self.client.post(
            reverse('accounts:login'),
            {'username': 'alex_member', 'password': 'wrong-password'},
        )
        self.assertEqual(bad_res.status_code, 200)
        self.assertFalse(bad_res.context['form'].is_valid())

        ok_res = self.client.post(
            reverse('accounts:login'),
            {'username': 'alex_member', 'password': 'StrongPassword!123'},
            follow=True,
        )
        self.assertEqual(ok_res.status_code, 200)
        self.assertTrue(ok_res.context['user'].is_authenticated)
        self.assertTemplateUsed(ok_res, 'accounts/dashboard.html')

    def test_dashboard_requires_login(self):
        res = self.client.get(reverse('accounts:dashboard'))
        self.assertRedirects(res, f"{reverse('accounts:login')}?next={reverse('accounts:dashboard')}")

    def test_authenticated_user_redirected_from_login_and_register(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('accounts:login')), reverse('accounts:dashboard'))
        self.assertRedirects(self.client.get(reverse('accounts:register')), reverse('accounts:dashboard'))

    def test_logout_requires_post_and_clears_session(self):
        self.client.force_login(self.user)
        get_res = self.client.get(reverse('accounts:logout'))
        self.assertEqual(get_res.status_code, 405)

        post_res = self.client.post(reverse('accounts:logout'), follow=True)
        self.assertEqual(post_res.status_code, 200)
        self.assertFalse(post_res.context['user'].is_authenticated)
