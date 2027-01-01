import datetime

from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from reservations.models import Reservation
from trainers.models import Trainer

from .models import GymClass


class ClassesTests(TestCase):
    def test_class_list_and_trainer_set_null(self):
        empty = self.client.get(reverse('classes:list'))
        self.assertEqual(empty.status_code, 200)
        self.assertContains(empty, 'Class Schedule Coming Soon')

        trainer = Trainer.objects.create(full_name='Chris Cole', specialty='Metcon', email='chris@example.com')
        gym_class = GymClass.objects.create(
            title='Morning WOD',
            trainer=trainer,
            day_of_week='Monday',
            start_time=datetime.time(6, 0),
            duration_minutes=60,
            capacity=16,
        )
        self.assertEqual(str(gym_class), 'Morning WOD (Monday 06:00)')

        res = self.client.get(reverse('classes:list'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Morning WOD')
        self.assertContains(res, 'Chris Cole')

        trainer.delete()
        gym_class.refresh_from_db()
        self.assertIsNone(gym_class.trainer)

    def test_gym_class_registered_in_admin(self):
        self.assertIn(GymClass, admin.site._registry)

    def test_timetable_orders_monday_to_sunday_and_calculates_seats(self):
        user = User.objects.create_user(username='seat_user', password='Password!123')
        friday = GymClass.objects.create(title='Friday Cardio', day_of_week='Friday', start_time=datetime.time(9, 0), capacity=1)
        monday = GymClass.objects.create(title='Monday Strength', day_of_week='Monday', start_time=datetime.time(6, 0), capacity=2)
        GymClass.objects.create(title='Hidden Session', day_of_week='Tuesday', start_time=datetime.time(7, 0), is_active=False)

        Reservation.objects.create(member=user, gym_class=friday, reserved_for_date=datetime.date.today(), status='confirmed')
        Reservation.objects.create(member=user, gym_class=monday, reserved_for_date=datetime.date.today(), status='cancelled')

        res = self.client.get(reverse('classes:list'))
        self.assertEqual(res.status_code, 200)
        self.assertNotContains(res, 'Hidden Session')
        body = res.content.decode()
        self.assertLess(body.index('Monday Strength'), body.index('Friday Cardio'))
        ordered = list(res.context['classes'])
        self.assertEqual([c.title for c in ordered], ['Monday Strength', 'Friday Cardio'])
        self.assertEqual(ordered[0].available_seats, 2)
        self.assertEqual(ordered[1].available_seats, 0)
        self.assertContains(res, 'Full')
        self.assertContains(res, 'timetable-desktop')
        self.assertContains(res, 'timetable-mobile')
