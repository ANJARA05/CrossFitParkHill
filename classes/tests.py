import datetime

from django.contrib import admin
from django.test import TestCase
from django.urls import reverse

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
