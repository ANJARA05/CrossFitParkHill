import datetime

from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from classes.models import GymClass

from .models import AttendanceRecord


class AttendanceTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='attend_a', password='Password!123')
        self.user_b = User.objects.create_user(username='attend_b', password='Password!123')
        self.class_a = GymClass.objects.create(title='Noon Sweat', day_of_week='Thursday', start_time=datetime.time(12, 0))
        self.class_b = GymClass.objects.create(title='Friday Mobility', day_of_week='Friday', start_time=datetime.time(16, 0))

    def test_attendance_requires_login(self):
        res = self.client.get(reverse('attendance:list'))
        self.assertRedirects(res, f"{reverse('accounts:login')}?next={reverse('attendance:list')}")

    def test_attendance_is_scoped_to_signed_in_user(self):
        today = datetime.date.today()
        rec_a = AttendanceRecord.objects.create(
            member=self.user_a, gym_class=self.class_a, attended_on=today, status='present'
        )
        AttendanceRecord.objects.create(
            member=self.user_b, gym_class=self.class_b, attended_on=today, status='absent'
        )
        self.assertIn('attend_a', str(rec_a))

        self.client.force_login(self.user_a)
        res = self.client.get(reverse('attendance:list'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Noon Sweat')
        self.assertNotContains(res, 'Friday Mobility')

    def test_attendance_registered_in_admin(self):
        self.assertIn(AttendanceRecord, admin.site._registry)
