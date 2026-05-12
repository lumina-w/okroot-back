from datetime import date, timedelta

from django.test import TestCase

from apps.diary.models import MealEntry
from apps.diary.services import get_daily_summary, get_weekly_summary
from apps.users.models import User


class DailySummaryTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="daily@example.com",
            name="Daily",
            password="testpass123",
        )
        self.user.daily_calorie_target = 2000
        self.user.save()

    def test_empty(self):
        summary = get_daily_summary(self.user, date(2026, 5, 12))
        self.assertEqual(summary["totals"]["kcal"], 0)
        self.assertEqual(summary["daily_calorie_target"], 2000)
        self.assertEqual(summary["by_meal_type"], {})

    def test_aggregates_macros(self):
        MealEntry.objects.create(
            user=self.user,
            name="Eggs",
            meal_type="breakfast",
            date=date(2026, 5, 12),
            kcal=200,
            protein_g=15,
            carbs_g=2,
            fat_g=14,
            fiber_g=0,
            sugar_g=0,
        )
        MealEntry.objects.create(
            user=self.user,
            name="Apple",
            meal_type="snack",
            date=date(2026, 5, 12),
            kcal=80,
            protein_g=0,
            carbs_g=22,
            fat_g=0,
            fiber_g=4,
            sugar_g=18,
        )
        # Other day, should not be included.
        MealEntry.objects.create(
            user=self.user,
            name="Toast",
            meal_type="breakfast",
            date=date(2026, 5, 11),
            kcal=150,
        )
        summary = get_daily_summary(self.user, date(2026, 5, 12))
        self.assertEqual(summary["totals"]["kcal"], 280)
        self.assertEqual(summary["totals"]["protein_g"], 15)
        self.assertEqual(summary["totals"]["sugar_g"], 18)
        self.assertEqual(len(summary["by_meal_type"]["breakfast"]), 1)
        self.assertEqual(len(summary["by_meal_type"]["snack"]), 1)

    def test_only_includes_own_user(self):
        other = User.objects.create_user(
            email="other@example.com",
            name="Other",
            password="testpass123",
        )
        MealEntry.objects.create(
            user=other,
            name="Theirs",
            meal_type="lunch",
            date=date(2026, 5, 12),
            kcal=999,
        )
        summary = get_daily_summary(self.user, date(2026, 5, 12))
        self.assertEqual(summary["totals"]["kcal"], 0)


class WeeklySummaryTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="week@example.com",
            name="Week",
            password="testpass123",
        )

    def test_seven_day_window(self):
        end = date(2026, 5, 12)
        MealEntry.objects.create(
            user=self.user,
            name="A",
            meal_type="breakfast",
            date=end,
            kcal=300,
        )
        MealEntry.objects.create(
            user=self.user,
            name="B",
            meal_type="lunch",
            date=end - timedelta(days=3),
            kcal=500,
        )
        # Outside window (8 days before).
        MealEntry.objects.create(
            user=self.user,
            name="C",
            meal_type="dinner",
            date=end - timedelta(days=7),
            kcal=999,
        )
        summary = get_weekly_summary(self.user, end_date=end)
        self.assertEqual(summary["start_date"], end - timedelta(days=6))
        self.assertEqual(summary["end_date"], end)
        self.assertEqual(summary["totals"]["kcal"], 800)
        self.assertEqual(len(summary["days"]), 7)
        last_day = summary["days"][-1]
        self.assertEqual(last_day["date"], end)
        self.assertEqual(last_day["totals"]["kcal"], 300)
