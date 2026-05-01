from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from apps.diary.models import DayLog, MealEntry
from apps.users.models import User


class DiaryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="diary-model@example.com",
            name="Diary Model",
            password="testpass123",
        )

    def test_day_log_is_unique_per_user_and_date(self):
        DayLog.objects.create(user=self.user, date=date(2026, 5, 1))

        with self.assertRaises(IntegrityError):
            DayLog.objects.create(user=self.user, date=date(2026, 5, 1))

    def test_meal_entry_creation(self):
        day_log = DayLog.objects.create(user=self.user, date=date(2026, 5, 1))

        entry = MealEntry.objects.create(
            day_log=day_log,
            meal_type=MealEntry.MEAL_BREAKFAST,
            food_name="Oatmeal",
            calories=320,
            protein="12.50",
            carbs="45.00",
            fat="8.00",
            fiber="6.00",
            notes="Gluten-free oats",
        )

        self.assertEqual(entry.day_log, day_log)
        self.assertEqual(entry.food_name, "Oatmeal")
        self.assertEqual(entry.meal_type, MealEntry.MEAL_BREAKFAST)
        self.assertEqual(str(entry), "Oatmeal (breakfast)")
