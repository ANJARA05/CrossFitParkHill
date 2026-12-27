from decimal import Decimal

from django.contrib import admin
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import MembershipPlan


class MembershipPlansTests(TestCase):
    def test_plan_list_empty_and_populated(self):
        empty = self.client.get(reverse('membership_plans:list'))
        self.assertEqual(empty.status_code, 200)
        self.assertContains(empty, 'Membership Plans Coming Soon')

        plan = MembershipPlan.objects.create(
            name='Unlimited Monthly',
            description='Access to all daily classes.',
            price=Decimal('150.00'),
            duration_days=30,
        )
        self.assertEqual(str(plan), 'Unlimited Monthly ($150.00)')

        populated = self.client.get(reverse('membership_plans:list'))
        self.assertEqual(populated.status_code, 200)
        self.assertContains(populated, 'Unlimited Monthly')

    def test_plan_name_unique(self):
        MembershipPlan.objects.create(name='Starter', description='Desc', price=Decimal('90.00'))
        with self.assertRaises(IntegrityError):
            MembershipPlan.objects.create(name='Starter', description='Dup', price=Decimal('95.00'))

    def test_plan_registered_in_admin(self):
        self.assertIn(MembershipPlan, admin.site._registry)
