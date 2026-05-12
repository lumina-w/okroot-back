from datetime import date, timedelta
from decimal import Decimal

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.diary.models import DailyHealthLog
from apps.users.models import User


class DailyHealthLogModelTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="h@example.com",
            name="H",
            password="testpass123",
        )

    def test_unique_per_day(self):
        from django.db import IntegrityError

        DailyHealthLog.objects.create(user=self.user, date=date(2026, 5, 12))
        with self.assertRaises(IntegrityError):
            DailyHealthLog.objects.create(user=self.user, date=date(2026, 5, 12))


class DailyHealthViewGetTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="h@example.com",
            name="H",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/diary/health/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_no_log_returns_null_data(self):
        response = self.client.get("/api/diary/health/?date=2026-05-12")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["data"])

    def test_returns_existing_log(self):
        DailyHealthLog.objects.create(
            user=self.user,
            date=date(2026, 5, 12),
            skin_status="clear",
            energy_level=4,
        )
        response = self.client.get("/api/diary/health/?date=2026-05-12")
        self.assertEqual(response.data["data"]["skin_status"], "clear")
        self.assertEqual(response.data["data"]["energy_level"], 4)

    def test_invalid_date(self):
        response = self.client.get("/api/diary/health/?date=bad")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_default_to_today(self):
        DailyHealthLog.objects.create(
            user=self.user,
            date=timezone.now().date(),
            skin_status="mild",
        )
        response = self.client.get("/api/diary/health/")
        self.assertEqual(response.data["data"]["skin_status"], "mild")


class DailyHealthViewPostTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="hp@example.com",
            name="HP",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_create_with_explicit_date(self):
        response = self.client.post(
            "/api/diary/health/",
            {
                "date": "2026-05-12",
                "skin_status": "clear",
                "energy_level": 4,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DailyHealthLog.objects.count(), 1)
        log = DailyHealthLog.objects.first()
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.date, date(2026, 5, 12))

    def test_create_defaults_date_to_today(self):
        response = self.client.post(
            "/api/diary/health/",
            {
                "skin_status": "mild",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        log = DailyHealthLog.objects.first()
        self.assertEqual(log.date, timezone.now().date())

    def test_post_upserts(self):
        self.client.post(
            "/api/diary/health/",
            {
                "date": "2026-05-12",
                "skin_status": "clear",
            },
            format="json",
        )
        response = self.client.post(
            "/api/diary/health/",
            {
                "date": "2026-05-12",
                "skin_status": "severe",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(DailyHealthLog.objects.count(), 1)
        log = DailyHealthLog.objects.first()
        self.assertEqual(log.skin_status, "severe")

    def test_invalid_energy_level(self):
        response = self.client.post(
            "/api/diary/health/",
            {
                "date": "2026-05-12",
                "energy_level": 10,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_date(self):
        response = self.client.post(
            "/api/diary/health/",
            {
                "date": "bad",
                "skin_status": "clear",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(
            "/api/diary/health/", {"skin_status": "clear"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class WeeklyHealthViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="hw@example.com",
            name="HW",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_seven_days_with_gaps(self):
        end = date(2026, 5, 12)
        DailyHealthLog.objects.create(user=self.user, date=end, skin_status="clear")
        DailyHealthLog.objects.create(
            user=self.user,
            date=end - timedelta(days=3),
            skin_status="mild",
        )
        response = self.client.get(
            f"/api/diary/health/week/?end_date={end.isoformat()}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(len(data["days"]), 7)
        filled = [d for d in data["days"] if d["log"]]
        self.assertEqual(len(filled), 2)

    def test_glucose_avg_only_when_diabetica(self):
        end = date(2026, 5, 12)
        DailyHealthLog.objects.create(
            user=self.user,
            date=end,
            glucose_mg_dl=Decimal("100.0"),
        )
        response = self.client.get(
            f"/api/diary/health/week/?end_date={end.isoformat()}"
        )
        self.assertNotIn("glucose_avg", response.data["data"])

        self.user.is_diabetica = True
        self.user.save()
        DailyHealthLog.objects.create(
            user=self.user,
            date=end - timedelta(days=1),
            glucose_mg_dl=Decimal("120.0"),
        )
        response = self.client.get(
            f"/api/diary/health/week/?end_date={end.isoformat()}"
        )
        self.assertEqual(response.data["data"]["glucose_avg"], Decimal("110.0"))

    def test_glucose_avg_null_when_diabetica_no_readings(self):
        self.user.is_diabetica = True
        self.user.save()
        response = self.client.get("/api/diary/health/week/")
        self.assertIsNone(response.data["data"]["glucose_avg"])

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/diary/health/week/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
