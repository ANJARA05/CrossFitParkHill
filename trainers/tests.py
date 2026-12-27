from django.contrib import admin
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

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
