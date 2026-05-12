from datetime import date
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from apps.diary.models import MealEntry
from apps.scanner.models import ScanEntry
from apps.users.models import User


def _png():
    buf = BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buf, format="PNG")
    return SimpleUploadedFile("label.png", buf.getvalue(), content_type="image/png")


class MealEntryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="meal@example.com",
            name="Meal",
            password="testpass123",
        )

    def test_create_minimal(self):
        entry = MealEntry.objects.create(
            user=self.user,
            name="Eggs",
            meal_type="breakfast",
            date=date(2026, 5, 12),
        )
        self.assertEqual(entry.meal_type, "breakfast")
        self.assertIsNone(entry.kcal)
        self.assertIsNone(entry.scan_entry)

    def test_str(self):
        entry = MealEntry.objects.create(
            user=self.user,
            name="Salad",
            meal_type="lunch",
            date=date(2026, 5, 12),
        )
        s = str(entry)
        self.assertIn("Salad", s)
        self.assertIn("lunch", s)

    def test_ordering(self):
        a = MealEntry.objects.create(
            user=self.user,
            name="A",
            meal_type="breakfast",
            date=date(2026, 5, 10),
        )
        b = MealEntry.objects.create(
            user=self.user,
            name="B",
            meal_type="breakfast",
            date=date(2026, 5, 12),
        )
        c = MealEntry.objects.create(
            user=self.user,
            name="C",
            meal_type="lunch",
            date=date(2026, 5, 12),
        )
        self.assertEqual(list(MealEntry.objects.all()), [b, c, a])

    def test_scan_entry_set_null_on_delete(self):
        scan = ScanEntry.objects.create(
            user=self.user, image=_png(), product_name="Yogur"
        )
        entry = MealEntry.objects.create(
            user=self.user,
            name="Yogur",
            meal_type="snack",
            date=date(2026, 5, 12),
            scan_entry=scan,
        )
        scan.delete()
        entry.refresh_from_db()
        self.assertIsNone(entry.scan_entry)
