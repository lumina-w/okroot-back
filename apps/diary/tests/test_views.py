from datetime import date, timedelta
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from apps.diary.models import MealEntry
from apps.scanner.models import ScanEntry
from apps.users.models import User


def _png_upload():
    buf = BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buf, format="PNG")
    return SimpleUploadedFile("label.png", buf.getvalue(), content_type="image/png")


class MealEntryListViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="u@example.com",
            name="U",
            password="testpass123",
        )
        self.other = User.objects.create_user(
            email="o@example.com",
            name="O",
            password="testpass123",
        )
        MealEntry.objects.create(
            user=self.user,
            name="Mine",
            meal_type="breakfast",
            date=date(2026, 5, 12),
            kcal=200,
        )
        MealEntry.objects.create(
            user=self.user,
            name="MineLunch",
            meal_type="lunch",
            date=date(2026, 5, 12),
            kcal=400,
        )
        MealEntry.objects.create(
            user=self.user,
            name="Yesterday",
            meal_type="dinner",
            date=date(2026, 5, 11),
            kcal=500,
        )
        MealEntry.objects.create(
            user=self.other,
            name="Theirs",
            meal_type="lunch",
            date=date(2026, 5, 12),
            kcal=999,
        )

    def test_list_unauthenticated(self):
        response = self.client.get("/api/diary/entries/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_only_own(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/diary/entries/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [e["name"] for e in response.data["data"]]
        self.assertIn("Mine", names)
        self.assertNotIn("Theirs", names)
        self.assertEqual(len(names), 3)

    def test_list_filter_by_date(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/diary/entries/?date=2026-05-12")
        self.assertEqual(len(response.data["data"]), 2)

    def test_list_filter_by_meal_type(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/diary/entries/?meal_type=breakfast")
        names = [e["name"] for e in response.data["data"]]
        self.assertEqual(names, ["Mine"])

    def test_list_filter_invalid_date(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/diary/entries/?date=not-a-date")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MealEntryCreateTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="c@example.com",
            name="C",
            password="testpass123",
        )
        self.other = User.objects.create_user(
            email="oc@example.com",
            name="OC",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_create_manual(self):
        response = self.client.post(
            "/api/diary/entries/",
            {
                "name": "Eggs",
                "meal_type": "breakfast",
                "date": "2026-05-12",
                "kcal": 200,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        entry = MealEntry.objects.get(pk=response.data["data"]["id"])
        self.assertEqual(entry.user, self.user)
        self.assertEqual(entry.kcal, 200)

    def test_create_invalid_meal_type(self):
        response = self.client.post(
            "/api/diary/entries/",
            {
                "name": "X",
                "meal_type": "midnight",
                "date": "2026-05-12",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_missing_required_fields(self):
        response = self.client.post("/api/diary/entries/", {"name": "X"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_from_scan_copies_nutrition(self):
        scan = ScanEntry.objects.create(
            user=self.user,
            image=_png_upload(),
            product_name="Yogur",
            kcal=120,
            protein_g=5,
            carbs_g=15,
            fat_g=3,
            fiber_g=0,
            sugar_g=12,
        )
        response = self.client.post(
            "/api/diary/entries/",
            {
                "meal_type": "snack",
                "date": "2026-05-12",
                "scan_entry": scan.pk,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        entry = MealEntry.objects.get(pk=response.data["data"]["id"])
        self.assertEqual(entry.kcal, 120)
        self.assertEqual(entry.protein_g, 5)
        self.assertEqual(entry.name, "Yogur")
        self.assertEqual(entry.scan_entry, scan)

    def test_create_from_scan_payload_overrides_scan(self):
        scan = ScanEntry.objects.create(
            user=self.user,
            image=_png_upload(),
            product_name="Yogur",
            kcal=120,
        )
        response = self.client.post(
            "/api/diary/entries/",
            {
                "name": "Yogur con miel",
                "meal_type": "snack",
                "date": "2026-05-12",
                "scan_entry": scan.pk,
                "kcal": 200,
            },
            format="json",
        )
        entry = MealEntry.objects.get(pk=response.data["data"]["id"])
        self.assertEqual(entry.kcal, 200)
        self.assertEqual(entry.name, "Yogur con miel")

    def test_create_with_others_scan_rejected(self):
        scan = ScanEntry.objects.create(user=self.other, image=_png_upload())
        response = self.client.post(
            "/api/diary/entries/",
            {
                "name": "X",
                "meal_type": "snack",
                "date": "2026-05-12",
                "scan_entry": scan.pk,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class MealEntryDetailTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="d@example.com",
            name="D",
            password="testpass123",
        )
        self.other = User.objects.create_user(
            email="od@example.com",
            name="OD",
            password="testpass123",
        )
        self.entry = MealEntry.objects.create(
            user=self.user,
            name="Eggs",
            meal_type="breakfast",
            date=date(2026, 5, 12),
        )
        self.other_entry = MealEntry.objects.create(
            user=self.other,
            name="Theirs",
            meal_type="lunch",
            date=date(2026, 5, 12),
        )

    def test_get_own(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/api/diary/entries/{self.entry.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_others_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f"/api/diary/entries/{self.other_entry.pk}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            f"/api/diary/entries/{self.entry.pk}/",
            {"kcal": 350},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.kcal, 350)

    def test_delete(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/api/diary/entries/{self.entry.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(MealEntry.objects.filter(pk=self.entry.pk).exists())


class DailySummaryViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="s@example.com",
            name="S",
            password="testpass123",
        )
        self.user.daily_calorie_target = 2000
        self.user.save()
        self.client.force_authenticate(user=self.user)
        MealEntry.objects.create(
            user=self.user,
            name="Eggs",
            meal_type="breakfast",
            date=date(2026, 5, 12),
            kcal=200,
            protein_g=15,
        )
        MealEntry.objects.create(
            user=self.user,
            name="Salad",
            meal_type="lunch",
            date=date(2026, 5, 12),
            kcal=400,
            protein_g=20,
        )

    def test_daily_summary(self):
        response = self.client.get("/api/diary/summary/?date=2026-05-12")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(data["totals"]["kcal"], 600)
        self.assertEqual(data["totals"]["protein_g"], 35)
        self.assertEqual(data["daily_calorie_target"], 2000)

    def test_daily_summary_invalid_date(self):
        response = self.client.get("/api/diary/summary/?date=bad")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_daily_summary_defaults_to_today(self):
        MealEntry.objects.create(
            user=self.user,
            name="Now",
            meal_type="dinner",
            date=timezone.now().date(),
            kcal=500,
        )
        response = self.client.get("/api/diary/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data["data"]["totals"]["kcal"], 500)


class WeeklySummaryViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="w@example.com",
            name="W",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_weekly_summary(self):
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
            date=end - timedelta(days=2),
            kcal=500,
        )
        response = self.client.get(
            f"/api/diary/summary/week/?end_date={end.isoformat()}"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(data["totals"]["kcal"], 800)
        self.assertEqual(len(data["days"]), 7)

    def test_weekly_summary_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/diary/summary/week/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
