from datetime import date, timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.diary.models import DayLog, MealEntry
from apps.users.models import User


class DiaryViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="diary@example.com",
            name="Diary User",
            password="testpass123",
        )
        self.other_user = User.objects.create_user(
            email="other-diary@example.com",
            name="Other Diary User",
            password="testpass123",
        )

    def test_create_entry(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/diary/entries/",
            {
                "date": "2026-05-01",
                "meal_type": MealEntry.MEAL_LUNCH,
                "food_name": "Rice bowl",
                "calories": 520,
                "protein": "22.50",
                "carbs": "70.00",
                "fat": "12.00",
                "fiber": "8.00",
                "notes": "No dairy",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["message"], "Meal entry created.")
        self.assertEqual(response.data["data"]["food_name"], "Rice bowl")
        self.assertEqual(response.data["data"]["date"], "2026-05-01")
        self.assertEqual(MealEntry.objects.count(), 1)

    def test_create_entry_auto_creates_day_log(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/diary/entries/",
            {
                "date": "2026-05-01",
                "meal_type": MealEntry.MEAL_BREAKFAST,
                "food_name": "Eggs",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            DayLog.objects.filter(user=self.user, date=date(2026, 5, 1)).exists()
        )

    def test_unauthorized_request_returns_401(self):
        response = self.client.post(
            "/api/diary/entries/",
            {
                "date": "2026-05-01",
                "meal_type": MealEntry.MEAL_SNACK,
                "food_name": "Apple",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("error", response.data)
        self.assertIn("detail", response.data)

    def test_invalid_data_returns_400(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/diary/entries/",
            {
                "date": "not-a-date",
                "meal_type": "brunch",
                "food_name": " ",
                "calories": -1,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)
        self.assertIn("detail", response.data)

    def test_day_log_returns_empty_structure_when_missing(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/diary/", {"date": "2026-05-01"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["date"], "2026-05-01")
        self.assertEqual(response.data["data"]["entries"], [])

    def test_entry_detail_is_owner_scoped(self):
        other_log = DayLog.objects.create(user=self.other_user, date=date(2026, 5, 1))
        other_entry = MealEntry.objects.create(
            day_log=other_log,
            meal_type=MealEntry.MEAL_DINNER,
            food_name="Other dinner",
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.get(f"/api/diary/entries/{other_entry.id}/")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("error", response.data)
        self.assertIn("detail", response.data)

    def test_patch_entry_owner_only(self):
        day_log = DayLog.objects.create(user=self.user, date=date(2026, 5, 1))
        entry = MealEntry.objects.create(
            day_log=day_log,
            meal_type=MealEntry.MEAL_SNACK,
            food_name="Apple",
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.patch(
            f"/api/diary/entries/{entry.id}/",
            {"food_name": "Green apple", "calories": 95},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        entry.refresh_from_db()
        self.assertEqual(entry.food_name, "Green apple")
        self.assertEqual(entry.calories, 95)

    def test_delete_entry_owner_only(self):
        day_log = DayLog.objects.create(user=self.user, date=date(2026, 5, 1))
        entry = MealEntry.objects.create(
            day_log=day_log,
            meal_type=MealEntry.MEAL_SNACK,
            food_name="Apple",
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.delete(f"/api/diary/entries/{entry.id}/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(MealEntry.objects.filter(id=entry.id).exists())

    def test_week_endpoint_includes_empty_days(self):
        today = timezone.localdate()
        logged_date = today - timedelta(days=2)
        day_log = DayLog.objects.create(user=self.user, date=logged_date)
        MealEntry.objects.create(
            day_log=day_log,
            meal_type=MealEntry.MEAL_LUNCH,
            food_name="Chicken salad",
            calories=430,
            protein="35.00",
            carbs="20.00",
            fat="18.00",
            fiber="7.00",
        )
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/diary/week/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        days = response.data["data"]["days"]
        self.assertEqual(len(days), 7)

        logged_day = next(day for day in days if day["date"] == str(logged_date))
        self.assertEqual(logged_day["calories"], 430)
        self.assertEqual(logged_day["entries_count"], 1)

        empty_days = [day for day in days if day["date"] != str(logged_date)]
        self.assertTrue(empty_days)
        for day in empty_days:
            self.assertEqual(day["calories"], 0)
            self.assertEqual(day["protein"], "0.00")
            self.assertEqual(day["carbs"], "0.00")
            self.assertEqual(day["fat"], "0.00")
            self.assertEqual(day["fiber"], "0.00")
            self.assertEqual(day["entries_count"], 0)
