import datetime

from django.contrib import admin
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from classes.models import GymClass

from .models import Trainer


class TrainersTests(TestCase):
    def test_trainer_list_empty_and_populated(self):
        empty = self.client.get(reverse('trainers:list'))
        self.assertEqual(empty.status_code, 200)
        self.assertContains(empty, 'Coaching Roster Coming Soon')

        trainer = Trainer.objects.create(
            full_name='Maya Brooks',
            specialty='Olympic Lifting',
            email='maya@crossfitparkhill.example',
            bio='Level 2 coach.',
        )
        self.assertEqual(str(trainer), 'Maya Brooks — Olympic Lifting')

        populated = self.client.get(reverse('trainers:list'))
        self.assertEqual(populated.status_code, 200)
        self.assertContains(populated, 'Maya Brooks')

    def test_trainer_email_unique(self):
        Trainer.objects.create(full_name='Coach One', specialty='Strength', email='coach@example.com')
        with self.assertRaises(IntegrityError):
            Trainer.objects.create(full_name='Coach Two', specialty='Cardio', email='coach@example.com')

    def test_trainer_registered_in_admin(self):
        self.assertIn(Trainer, admin.site._registry)

    def test_trainers_page_hides_inactive_and_lists_active_classes(self):
        active = Trainer.objects.create(full_name='Sam Coach', specialty='Functional Fitness', email='sam@example.com')
        Trainer.objects.create(full_name='Inactive Coach', specialty='Cardio', email='off@example.com', is_active=False)
        GymClass.objects.create(title='Sam Mobility', trainer=active, day_of_week='Monday', start_time=datetime.time(10, 0))
        GymClass.objects.create(title='Sam Old Class', trainer=active, day_of_week='Tuesday', start_time=datetime.time(10, 0), is_active=False)

        res = self.client.get(reverse('trainers:list'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Sam Coach')
        self.assertContains(res, 'Sam Mobility')
        self.assertNotContains(res, 'Inactive Coach')
        self.assertNotContains(res, 'Sam Old Class')
        self.assertContains(res, 'No biography has been published yet.')
