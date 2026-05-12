from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.diary.models import DailyHealthLog, MealEntry
from apps.insights.models import WaterLog
from apps.users.models import User


def _today():
    return timezone.now().date()


def _mk_meal(user, when, name="Eggs", meal_type="breakfast", **macros):
    defaults = {"kcal": 0, "protein_g": 0, "carbs_g": 0, "fiber_g": 0}
    defaults.update(macros)
    return MealEntry.objects.create(
        user=user,
        name=name,
        meal_type=meal_type,
        date=when,
        **defaults,
    )


class WeeklySummaryViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="w@example.com",
            name="W",
            password="testpass123",
        )

    def test_unauthenticated(self):
        response = self.client.get("/api/insights/weekly/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_returns_seven_days(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/weekly/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(len(data["days"]), 7)
        self.assertIn("summary", data)
        self.assertIn("alerts", data)

    def test_alerts_protein_and_fiber_low(self):
        self.client.force_authenticate(user=self.user)
        # No meals → avg=0, both alerts should fire.
        response = self.client.get("/api/insights/weekly/")
        alert_types = {a["type"] for a in response.data["data"]["alerts"]}
        self.assertIn("protein_low", alert_types)
        self.assertIn("fiber_low", alert_types)

    def test_no_protein_alert_when_meeting_target(self):
        # 7 days × 100g protein → avg 100, no protein_low alert.
        # Add fiber too so we can check protein independently.
        for offset in range(7):
            _mk_meal(
                self.user,
                _today() - timedelta(days=offset),
                protein_g=100,
                fiber_g=30,
            )
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/weekly/")
        alert_types = {a["type"] for a in response.data["data"]["alerts"]}
        self.assertNotIn("protein_low", alert_types)
        self.assertNotIn("fiber_low", alert_types)

    def test_skin_correlation_for_diabetica_with_two_flares(self):
        self.user.is_diabetica = True
        self.user.save()
        flare_day_1 = _today() - timedelta(days=1)
        flare_day_2 = _today() - timedelta(days=2)
        DailyHealthLog.objects.create(
            user=self.user,
            date=flare_day_1,
            skin_status="moderate",
        )
        DailyHealthLog.objects.create(
            user=self.user,
            date=flare_day_2,
            skin_status="severe",
        )
        _mk_meal(self.user, flare_day_1, name="Pizza")
        _mk_meal(self.user, flare_day_2, name="Pizza")
        _mk_meal(self.user, flare_day_1, name="Helado")

        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/weekly/")
        alerts = response.data["data"]["alerts"]
        skin_alerts = [a for a in alerts if a["type"] == "skin_correlation"]
        self.assertEqual(len(skin_alerts), 1)
        self.assertIn("pizza", skin_alerts[0]["top_foods"])

    def test_no_skin_correlation_when_only_one_flare(self):
        self.user.is_diabetica = True
        self.user.save()
        DailyHealthLog.objects.create(
            user=self.user,
            date=_today() - timedelta(days=1),
            skin_status="severe",
        )
        _mk_meal(self.user, _today() - timedelta(days=1), name="Pizza")
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/weekly/")
        skin_alerts = [
            a
            for a in response.data["data"]["alerts"]
            if a["type"] == "skin_correlation"
        ]
        self.assertEqual(skin_alerts, [])


class StreakViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="s@example.com",
            name="S",
            password="testpass123",
        )

    def test_unauthenticated(self):
        response = self.client.get("/api/insights/streak/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_zero_streak_when_no_entries(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/streak/")
        self.assertEqual(response.data["data"]["current_streak"], 0)
        self.assertIsNone(response.data["data"]["last_entry_date"])

    def test_counts_consecutive_days_including_today(self):
        _mk_meal(self.user, _today())
        _mk_meal(self.user, _today() - timedelta(days=1))
        _mk_meal(self.user, _today() - timedelta(days=2))
        # Gap: skip day -3.
        _mk_meal(self.user, _today() - timedelta(days=4))
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/streak/")
        self.assertEqual(response.data["data"]["current_streak"], 3)

    def test_streak_zero_when_today_missing(self):
        _mk_meal(self.user, _today() - timedelta(days=1))
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/streak/")
        self.assertEqual(response.data["data"]["current_streak"], 0)


class GlycemicViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="g@example.com",
            name="G",
            password="testpass123",
        )

    def test_unauthenticated(self):
        response = self.client.get("/api/insights/glycemic/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_diabetica_returns_403(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/glycemic/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_diabetica_returns_data(self):
        self.user.is_diabetica = True
        self.user.save()
        _mk_meal(self.user, _today(), carbs_g=50)
        DailyHealthLog.objects.create(
            user=self.user,
            date=_today(),
            glucose_mg_dl=Decimal("110.0"),
        )
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/insights/glycemic/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(len(data["days"]), 7)
        today_entry = data["days"][-1]
        self.assertEqual(today_entry["carbs_g"], 50)
        # GL = 50 * 60 / 100 = 30
        self.assertEqual(today_entry["estimated_gl"], 30)
        self.assertEqual(today_entry["glucose_mg_dl"], 110.0)
        self.assertEqual(data["weekly_avg_glucose_mg_dl"], 110.0)
        self.assertIn("targets", data)


class WaterLogViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="wat@example.com",
            name="Wat",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/insights/water/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_creates_log_if_missing(self):
        self.assertEqual(WaterLog.objects.count(), 0)
        response = self.client.get("/api/insights/water/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(WaterLog.objects.count(), 1)
        data = response.data["data"]
        self.assertEqual(data["glasses"], 0)
        self.assertEqual(data["percentage"], 0)
        self.assertFalse(data["goal_reached"])

    def test_patch_updates_glasses(self):
        response = self.client.patch(
            "/api/insights/water/",
            {"glasses": 5},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(data["glasses"], 5)
        self.assertEqual(data["percentage"], 62)  # round(62.5)=62 via banker's rounding
        self.assertFalse(data["goal_reached"])

    def test_patch_goal_reached_at_eight(self):
        response = self.client.patch(
            "/api/insights/water/",
            {"glasses": 8},
            format="json",
        )
        self.assertEqual(response.data["data"]["glasses"], 8)
        self.assertTrue(response.data["data"]["goal_reached"])
        self.assertEqual(response.data["data"]["percentage"], 100)

    def test_patch_glasses_over_max_returns_400(self):
        response = self.client.patch(
            "/api/insights/water/",
            {"glasses": 9},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_negative_glasses_returns_400(self):
        response = self.client.patch(
            "/api/insights/water/",
            {"glasses": -1},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class WaterLogModelTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="wm@example.com",
            name="WM",
            password="testpass123",
        )

    def test_properties(self):
        log = WaterLog.objects.create(user=self.user, date=_today(), glasses=4)
        self.assertFalse(log.goal_reached)
        self.assertEqual(log.percentage, 50)
        log.glasses = 8
        self.assertTrue(log.goal_reached)
        self.assertEqual(log.percentage, 100)

    def test_unique_together(self):
        from django.db import IntegrityError

        WaterLog.objects.create(user=self.user, date=_today())
        with self.assertRaises(IntegrityError):
            WaterLog.objects.create(user=self.user, date=_today())
