"""Unit tests for symbols exported by ``apps.scanner.services``.

Integration coverage of the ``analyze_scan_image`` pipeline lives in
``test_views.py`` (validation, rate limiting, fallback) and
``test_scanner_layered.py`` (trigger overrides, end-to-end persistence).
This file only covers ``build_system_prompt`` directly.
"""

from django.test import TestCase

from apps.scanner.services import build_system_prompt
from apps.users.models import User


class BuildSystemPromptTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="prompt@example.com",
            name="Prompt User",
            password="testpass123",
        )

    def test_no_triggers_excludes_personal_triggers_section(self):
        prompt = build_system_prompt(self.user)
        self.assertNotIn("REACCIÓN PERSONAL CONFIRMADA", prompt)

    def test_passed_triggers_appear_in_prompt(self):
        prompt = build_system_prompt(
            self.user, personal_triggers=["leche", "maltodextrina"]
        )
        self.assertIn("REACCIÓN PERSONAL CONFIRMADA", prompt)
        self.assertIn("leche", prompt)
        self.assertIn("maltodextrina", prompt)

    def test_no_conditions_excludes_conditions_section(self):
        prompt = build_system_prompt(self.user)
        self.assertNotIn("CONDICIONES DEL USUARIO", prompt)

    def test_celiac_user_gets_celiac_section(self):
        self.user.is_celiaca = True
        self.user.save()
        prompt = build_system_prompt(self.user)
        self.assertIn("CELIAQUÍA", prompt)
        self.assertIn("maltodextrina", prompt)  # listed in the celiac block

    def test_diabetic_user_gets_diabetes_section(self):
        self.user.is_diabetica = True
        self.user.save()
        prompt = build_system_prompt(self.user)
        self.assertIn("DIABETES", prompt)

    def test_lactose_user_gets_lactose_section(self):
        self.user.is_lactosa = True
        self.user.save()
        prompt = build_system_prompt(self.user)
        self.assertIn("INTOLERANCIA A LA LACTOSA", prompt)

    def test_prompt_specifies_required_output_format(self):
        prompt = build_system_prompt(self.user)
        # The parser in `analyze_scan_image` relies on these field labels.
        for field in (
            "NOMBRE:",
            "VEREDICTO:",
            "RIESGO_TRAZAS:",
            "CONDICIONES_AFECTADAS:",
            "INGREDIENTES_PROBLEMA:",
            "RAZON:",
        ):
            self.assertIn(field, prompt)
