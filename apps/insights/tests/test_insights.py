from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.diary.models import DayLog, MealEntry
from apps.insights.models import WaterLog
from apps.insights.services import get_streak, get_weekly_summary
from apps.recipes.models import Recipe, RecipeFavorite
from apps.users.models import User

WEEKLY_URL = "/api/insights/weekly/"
STREAK_URL = "/api/insights/streak/"
GLYCEMIC_URL = "/api/insights/glycemic/"
WATER_URL = "/api/insights/water/"
SHOPPING_URL = "/api/insights/shopping-list/"


def make_user(email, **kwargs):
    return User.objects.create_user(
        email=email,
        name=kwargs.pop("name", "Test User"),
        password="testpass123",
        **kwargs,
    )


def make_recipe(**overrides):
    index = Recipe.objects.count() + 1
    base = {
        "name": f"Receta {index}",
        "description": "test",
        "meal_type": "snack",
        "prep_time_min": 10,
        "difficulty": "easy",
        "calories": 200,
        "protein_g": "12.0",
        "carbs_g": "20.0",
        "fat_g": "5.0",
        "fiber_g": "3.0",
        "is_sin_tacc": True,
        "is_sin_lactosa": True,
        "is_sin_azucar": True,
        "is_bajo_ig": True,
        "ingredients": ["ingrediente 1", "ingrediente 2"],
        "steps": ["Paso 1.", "Paso 2."],
        "is_published": True,
    }
    base.update(overrides)
    return Recipe.objects.create(**base)


def make_day_log(user, date, entries=None):
    dl, _ = DayLog.objects.get_or_create(user=user, date=date)
    for entry_data in (entries or []):
        MealEntry.objects.create(day_log=dl, **entry_data)
    return dl


def default_entry(**overrides):
    base = {
        "meal_type": "lunch",
        "food_name": "Pollo",
        "estimated_calories": 500,
        "protein_g": Decimal("40.0"),
        "carbs_g": Decimal("30.0"),
        "fat_g": Decimal("15.0"),
        "fiber_g": Decimal("5.0"),
    }
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# WaterLog model
# ---------------------------------------------------------------------------

class WaterLogModelTests(TestCase):
    def setUp(self):
        self.user = make_user("water@test.com")

    def test_create_water_log(self):
        log = WaterLog.objects.create(user=self.user, date=timezone.localdate(), glasses=4)
        self.assertEqual(log.glasses, 4)
        self.assertFalse(log.goal_reached)
        self.assertIsNone(log.pk.__class__.__mro__[0] if False else None)  # just existence check
        self.assertIsNotNone(log.pk)

    def test_goal_reached_true_at_eight(self):
        log = WaterLog.objects.create(user=self.user, date=timezone.localdate(), glasses=8)
        self.assertTrue(log.goal_reached)

    def test_percentage_calculation(self):
        log = WaterLog.objects.create(user=self.user, date=timezone.localdate(), glasses=4)
        self.assertEqual(log.percentage, 50)


# ---------------------------------------------------------------------------
# Weekly summary
# ---------------------------------------------------------------------------

class WeeklySummaryTests(APITestCase):
    def setUp(self):
        self.user = make_user(
            "weekly@test.com",
            is_diabetica=True,
            daily_calorie_target=2000,
            tdee_kcal=2000,
        )
        today = timezone.localdate()
        for i in range(7):
            make_day_log(
                self.user,
                today - timedelta(days=i),
                entries=[default_entry(protein_g=Decimal("90.0"))],
            )

    def test_unauthenticated_returns_401(self):
        response = self.client.get(WEEKLY_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_returns_required_fields(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(WEEKLY_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for field in [
            "date_from", "date_to", "avg_calories", "avg_protein",
            "days_on_target_calories", "days_on_target_protein",
            "days_logged", "current_streak", "alerts",
        ]:
            self.assertIn(field, response.data)

    def test_avg_protein_calculated_correctly(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(WEEKLY_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data["avg_protein"], 90.0, places=0)

    def test_days_on_target_protein(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(WEEKLY_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["days_on_target_protein"], 7)

    def test_protein_alert_when_below_80(self):
        user_low = make_user(
            "lowprot@test.com",
            daily_calorie_target=2000,
            tdee_kcal=2000,
        )
        today = timezone.localdate()
        make_day_log(
            user_low,
            today,
            entries=[default_entry(protein_g=Decimal("40.0"))],
        )
        self.client.force_authenticate(user=user_low)
        response = self.client.get(WEEKLY_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        alerts = response.data["alerts"]
        self.assertTrue(any("proteína" in a.lower() for a in alerts))


# ---------------------------------------------------------------------------
# Streak
# ---------------------------------------------------------------------------

class StreakTests(APITestCase):
    def setUp(self):
        self.user = make_user("streak@test.com")

    def test_unauthenticated_returns_401(self):
        response = self.client.get(STREAK_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_no_entries_streak_zero(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(STREAK_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["current_streak"], 0)

    def test_three_consecutive_days_streak(self):
        today = timezone.localdate()
        for i in range(3):
            make_day_log(
                self.user,
                today - timedelta(days=i),
                entries=[default_entry()],
            )
        self.client.force_authenticate(user=self.user)
        response = self.client.get(STREAK_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["current_streak"], 3)

    def test_gap_breaks_streak(self):
        today = timezone.localdate()
        make_day_log(self.user, today, entries=[default_entry()])
        make_day_log(self.user, today - timedelta(days=2), entries=[default_entry()])
        self.client.force_authenticate(user=self.user)
        response = self.client.get(STREAK_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["current_streak"], 1)


# ---------------------------------------------------------------------------
# Glycemic
# ---------------------------------------------------------------------------

class GlycemicTests(APITestCase):
    def setUp(self):
        self.diabetic_user = make_user(
            "diab@test.com", is_diabetica=True, daily_calorie_target=2000
        )
        self.normal_user = make_user("normal@test.com")

    def test_unauthenticated_returns_401(self):
        response = self.client.get(GLYCEMIC_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_diabetic_returns_403(self):
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(GLYCEMIC_URL)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_diabetic_returns_seven_days(self):
        self.client.force_authenticate(user=self.diabetic_user)
        response = self.client.get(GLYCEMIC_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["days"]), 7)

    def test_weekly_avg_gl_formula(self):
        recipe = make_recipe(is_bajo_ig=True)  # IG=40
        today = timezone.localdate()
        make_day_log(
            self.diabetic_user,
            today,
            entries=[default_entry(carbs_g=Decimal("100.0"), recipe=recipe)],
        )
        self.client.force_authenticate(user=self.diabetic_user)
        response = self.client.get(GLYCEMIC_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # GL for today = (40 * 100) / 100 = 40.0; avg over 7 days = 40/7 ≈ 5.71
        expected_avg = round(40.0 / 7, 2)
        self.assertAlmostEqual(response.data["weekly_avg_gl"], expected_avg, places=1)


# ---------------------------------------------------------------------------
# Water
# ---------------------------------------------------------------------------

class WaterLogTests(APITestCase):
    def setUp(self):
        self.user = make_user("water2@test.com")

    def test_unauthenticated_returns_401(self):
        response = self.client.get(WATER_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_creates_log_with_zero_glasses(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(WATER_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["glasses"], 0)
        self.assertEqual(WaterLog.objects.filter(user=self.user).count(), 1)

    def test_patch_updates_glasses(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(WATER_URL, {"glasses": 5}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["glasses"], 5)

    def test_patch_nine_glasses_returns_400(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(WATER_URL, {"glasses": 9}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_twice_does_not_duplicate(self):
        self.client.force_authenticate(user=self.user)
        self.client.get(WATER_URL)
        self.client.get(WATER_URL)
        self.assertEqual(WaterLog.objects.filter(user=self.user).count(), 1)


# ---------------------------------------------------------------------------
# Shopping list
# ---------------------------------------------------------------------------

class ShoppingListTests(APITestCase):
    def setUp(self):
        self.user = make_user("shop@test.com")

    def test_unauthenticated_returns_401(self):
        response = self.client.get(SHOPPING_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_no_favorites_returns_empty(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(SHOPPING_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["ingredients"], [])

    def test_favorites_ingredients_sorted(self):
        r1 = make_recipe(
            name="Receta A",
            ingredients=["zanahoria", "apio"],
        )
        r2 = make_recipe(
            name="Receta B",
            ingredients=["brócoli", "pollo"],
        )
        RecipeFavorite.objects.create(user=self.user, recipe=r1)
        RecipeFavorite.objects.create(user=self.user, recipe=r2)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(SHOPPING_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ingredients = response.data["ingredients"]
        self.assertIn("zanahoria", ingredients)
        self.assertIn("brócoli", ingredients)
        self.assertEqual(ingredients, sorted(set(ingredients)))
        self.assertEqual(len(response.data["recipes_included"]), 2)
