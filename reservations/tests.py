import datetime

from django.contrib import admin
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from classes.models import GymClass

from .models import Reservation


class ReservationsTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='user_a', password='Password!123')
        self.user_b = User.objects.create_user(username='user_b', password='Password!123')
        self.gym_class = GymClass.objects.create(
            title='Strength Lab',
            day_of_week='Tuesday',
            start_time=datetime.time(17, 30),
        )

    def test_reservation_list_requires_login(self):
        res = self.client.get(reverse('reservations:list'))
        self.assertRedirects(res, f"{reverse('accounts:login')}?next={reverse('reservations:list')}")

    def test_reservation_isolation_and_unique_constraint(self):
        today = datetime.date.today()
        r_a = Reservation.objects.create(member=self.user_a, gym_class=self.gym_class, reserved_for_date=today)
        other_class = GymClass.objects.create(
            title='Evening Metcon',
            day_of_week='Wednesday',
            start_time=datetime.time(18, 0),
        )
        Reservation.objects.create(member=self.user_b, gym_class=other_class, reserved_for_date=today)

        self.assertIn('user_a', str(r_a))
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Reservation.objects.create(member=self.user_a, gym_class=self.gym_class, reserved_for_date=today)

        self.client.force_login(self.user_a)
        res = self.client.get(reverse('reservations:list'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Strength Lab')
        self.assertNotContains(res, 'Evening Metcon')

    def test_reservation_registered_in_admin(self):
        self.assertIn(Reservation, admin.site._registry)
