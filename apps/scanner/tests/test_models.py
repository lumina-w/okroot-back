from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from apps.scanner.models import ScanEntry
from apps.users.models import User


def _png_bytes():
    buf = BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buf, format="PNG")
    return buf.getvalue()


class ScanEntryModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="scan@example.com",
            name="Scan User",
            password="testpass123",
        )

    def _make_image(self, name="label.png"):
        return SimpleUploadedFile(name, _png_bytes(), content_type="image/png")

    def test_create_minimal(self):
        scan = ScanEntry.objects.create(user=self.user, image=self._make_image())
        self.assertIsNotNone(scan.pk)
        self.assertEqual(scan.user, self.user)
        self.assertEqual(scan.product_name, "")
        self.assertIsNone(scan.kcal)

    def test_create_with_parsed_fields(self):
        scan = ScanEntry.objects.create(
            user=self.user,
            image=self._make_image(),
            product_name="Yogur natural",
            brand="AlpinaSinLactosa",
            kcal=120,
            protein_g=5.5,
            contains_gluten=False,
            contains_lactose=False,
        )
        self.assertEqual(scan.kcal, 120)
        self.assertEqual(scan.protein_g, 5.5)
        self.assertFalse(scan.contains_gluten)

    def test_str(self):
        scan = ScanEntry.objects.create(
            user=self.user,
            image=self._make_image(),
            product_name="Galletas",
        )
        self.assertIn("Galletas", str(scan))
        self.assertIn(self.user.email, str(scan))

    def test_ordering_by_created_at_desc(self):
        first = ScanEntry.objects.create(user=self.user, image=self._make_image())
        second = ScanEntry.objects.create(user=self.user, image=self._make_image())
        self.assertEqual(list(ScanEntry.objects.all()), [second, first])
