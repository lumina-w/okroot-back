from unittest.mock import patch

from django.test import TestCase, override_settings
from google.auth.exceptions import TransportError

from apps.users.models import User
from apps.users.services import (
    GoogleAuthenticationError,
    GoogleAuthenticationUnavailable,
    authenticate_google_user,
)


@override_settings(GOOGLE_CLIENT_ID="google-client-id.apps.googleusercontent.com")
class GoogleAuthenticationServiceTest(TestCase):
    @patch("apps.users.services.google_id_token.verify_oauth2_token")
    def test_creates_verified_user_with_unusable_password(self, verify_token):
        verify_token.return_value = {
            "email": "new-google@example.com",
            "email_verified": True,
            "name": "New Google User",
        }

        user = authenticate_google_user(credential="valid-token")

        self.assertEqual(user.email, "new-google@example.com")
        self.assertEqual(user.name, "New Google User")
        self.assertTrue(user.is_email_verified)
        self.assertFalse(user.has_usable_password())

    @patch("apps.users.services.google_id_token.verify_oauth2_token")
    def test_reuses_existing_user_case_insensitively(self, verify_token):
        existing = User.objects.create_user(
            email="existing@example.com",
            name="Existing User",
            password="securepass123",
        )
        verify_token.return_value = {
            "email": "Existing@example.com",
            "email_verified": True,
            "name": "Google Name",
        }

        user = authenticate_google_user(credential="valid-token")

        self.assertEqual(user.pk, existing.pk)
        self.assertTrue(user.is_email_verified)
        self.assertTrue(user.has_usable_password())

    @patch("apps.users.services.google_id_token.verify_oauth2_token")
    def test_rejects_unverified_email(self, verify_token):
        verify_token.return_value = {
            "email": "unverified@example.com",
            "email_verified": False,
        }

        with self.assertRaises(GoogleAuthenticationError):
            authenticate_google_user(credential="valid-token")

    @patch("apps.users.services.google_id_token.verify_oauth2_token")
    def test_reports_google_transport_failure_as_unavailable(self, verify_token):
        verify_token.side_effect = TransportError("provider unavailable")

        with self.assertRaises(GoogleAuthenticationUnavailable):
            authenticate_google_user(credential="valid-token")

    @override_settings(GOOGLE_CLIENT_ID="")
    def test_requires_google_client_id(self):
        with self.assertRaises(GoogleAuthenticationError):
            authenticate_google_user(credential="valid-token")
