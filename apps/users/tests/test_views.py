from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import User, UserTrigger
from apps.users.utils import calculate_calorie_target, calculate_tdee


class RegisterViewTest(APITestCase):
    def test_register_success(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "new@example.com",
                "name": "New User",
                "password": "securepass123",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        self.assertEqual(response.data["user"]["email"], "new@example.com")

    def test_register_duplicate_email(self):
        User.objects.create_user(
            email="dup@example.com", name="Existing", password="pass1234"
        )
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "dup@example.com",
                "name": "New User",
                "password": "securepass123",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_short_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "short@example.com",
                "name": "Short Pass",
                "password": "1234567",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_fields(self):
        response = self.client.post(
            "/api/auth/register/", {"email": "only@example.com"}
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="login@example.com",
            name="Login User",
            password="testpass123",
        )

    def test_login_success(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": "login@example.com",
                "password": "testpass123",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)

    def test_login_wrong_password(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": "login@example.com",
                "password": "wrongpassword",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_unknown_email(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": "nobody@example.com",
                "password": "testpass123",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class MeViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="me@example.com",
            name="Me User",
            password="testpass123",
        )

    def test_me_unauthenticated(self):
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/auth/me/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["email"], self.user.email)


class OnboardingViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="onboard@example.com",
            name="Onboard User",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_onboarding_sets_complete_and_tdee(self):
        response = self.client.post(
            "/api/auth/onboarding/",
            {
                "weight_kg": 60,
                "height_cm": 165,
                "age": 30,
                "activity_level": "sedentary",
                "fit_goal": "maintain",
                "is_celiaca": True,
                "is_diabetica": False,
                "is_lactosa": False,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.onboarding_complete)
        self.assertIsNotNone(self.user.tdee_kcal)
        self.assertEqual(self.user.tdee_kcal, 1584)
        self.assertTrue(self.user.is_celiaca)

    def test_onboarding_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.post("/api/auth/onboarding/", {"weight_kg": 60})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_onboarding_invalid_data(self):
        response = self.client.post(
            "/api/auth/onboarding/",
            {
                "weight_kg": -10,
                "height_cm": 165,
                "age": 30,
                "activity_level": "sedentary",
                "fit_goal": "maintain",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ProfileUpdateViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="profile@example.com",
            name="Profile User",
            password="testpass123",
        )
        self.user.weight_kg = 60
        self.user.height_cm = 165
        self.user.age = 30
        self.user.activity_level = "sedentary"
        self.user.fit_goal = "maintain"
        self.user.tdee_kcal = calculate_tdee(60, 165, 30, "sedentary")
        self.user.daily_calorie_target = calculate_calorie_target(
            self.user.tdee_kcal, "maintain"
        )
        self.user.save()
        self.client.force_authenticate(user=self.user)

    def test_profile_update_name(self):
        response = self.client.patch("/api/auth/profile/", {"name": "Updated Name"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.name, "Updated Name")

    def test_profile_update_recalculates_tdee(self):
        original_tdee = self.user.tdee_kcal
        response = self.client.patch("/api/auth/profile/", {"weight_kg": 70})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        expected_tdee = calculate_tdee(70, 165, 30, "sedentary")
        self.assertEqual(self.user.tdee_kcal, expected_tdee)
        self.assertNotEqual(self.user.tdee_kcal, original_tdee)

    def test_profile_update_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.patch("/api/auth/profile/", {"name": "Hacker"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


TRIGGERS_URL = "/api/auth/triggers/"


def trigger_url(pk):
    return f"/api/auth/triggers/{pk}/"


def make_user(email, **kwargs):
    return User.objects.create_user(
        email=email,
        name=kwargs.pop("name", "Test User"),
        password="testpass123",
        **kwargs,
    )


class UserTriggerTests(APITestCase):
    def setUp(self):
        self.user = make_user("triggers@test.com")
        self.other = make_user("other_triggers@test.com")
        self.client.force_authenticate(user=self.user)

    def test_unauthenticated_returns_401(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(TRIGGERS_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_own_triggers(self):
        UserTrigger.objects.create(
            user=self.user, ingredient_name="gluten", condition="celiac"
        )
        UserTrigger.objects.create(
            user=self.other, ingredient_name="lactosa", condition="lactose"
        )
        response = self.client.get(TRIGGERS_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["ingredient_name"], "gluten")

    def test_create_trigger_returns_201(self):
        payload = {
            "ingredient_name": "maltodextrina",
            "condition": "celiac",
            "notes": "Me genera síntomas digestivos.",
        }
        response = self.client.post(TRIGGERS_URL, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["data"]["ingredient_name"], "maltodextrina")
        self.assertEqual(response.data["data"]["condition"], "celiac")
        self.assertTrue(response.data["data"]["confirmed"])
        self.assertEqual(UserTrigger.objects.filter(user=self.user).count(), 1)

    def test_create_duplicate_returns_400(self):
        UserTrigger.objects.create(
            user=self.user, ingredient_name="gluten", condition="celiac"
        )
        response = self.client.post(
            TRIGGERS_URL,
            {"ingredient_name": "gluten", "condition": "celiac"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_invalid_condition_returns_400(self):
        response = self.client.post(
            TRIGGERS_URL,
            {"ingredient_name": "gluten", "condition": "pollen"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_own_trigger_returns_204(self):
        trigger = UserTrigger.objects.create(
            user=self.user, ingredient_name="caseína", condition="lactose"
        )
        response = self.client.delete(trigger_url(trigger.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(UserTrigger.objects.filter(pk=trigger.pk).exists())

    def test_delete_other_users_trigger_returns_404(self):
        trigger = UserTrigger.objects.create(
            user=self.other, ingredient_name="caseína", condition="lactose"
        )
        response = self.client.delete(trigger_url(trigger.pk))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(UserTrigger.objects.filter(pk=trigger.pk).exists())
