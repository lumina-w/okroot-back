import hashlib
import hmac
import json
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APITestCase

from apps.payments.models import Subscription
from apps.users.models import User

MP_CHECKOUT_URL = "/api/payments/checkout/mercadopago/"
STRIPE_CHECKOUT_URL = "/api/payments/checkout/stripe/"
MP_WEBHOOK_URL = "/api/payments/webhook/mercadopago/"
STRIPE_WEBHOOK_URL = "/api/payments/webhook/stripe/"
SUBSCRIPTION_URL = "/api/payments/subscription/"


def make_user(email, **kwargs):
    return User.objects.create_user(
        email=email,
        name=kwargs.pop("name", "View User"),
        password="testpass123",
        **kwargs,
    )


class SubscriptionViewTests(APITestCase):
    def setUp(self):
        self.user = make_user("sub@test.com")

    def test_get_subscription_returns_free_plan(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(SUBSCRIPTION_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["plan"], Subscription.PLAN_FREE)
        self.assertEqual(response.data["data"]["status"], Subscription.STATUS_ACTIVE)

    def test_get_subscription_unauthenticated_401(self):
        response = self.client.get(SUBSCRIPTION_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class CheckoutViewTests(APITestCase):
    def setUp(self):
        self.user = make_user("checkout@test.com")
        self.client.force_authenticate(user=self.user)

    @patch("apps.payments.services.mercadopago")
    def test_mercadopago_checkout_success(self, mock_mp):
        mock_mp.SDK.return_value.preference.return_value.create.return_value = {
            "response": {"init_point": "https://mp.com/checkout/1", "id": "pref_1"}
        }
        response = self.client.post(MP_CHECKOUT_URL, {"plan": "pro"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["data"]["checkout_url"], "https://mp.com/checkout/1"
        )

    @patch("apps.payments.services.stripe")
    def test_stripe_checkout_success(self, mock_stripe):
        mock_stripe.checkout.Session.create.return_value = {
            "url": "https://checkout.stripe.com/1",
            "id": "cs_1",
        }
        response = self.client.post(STRIPE_CHECKOUT_URL, {"plan": "pro"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["data"]["checkout_url"], "https://checkout.stripe.com/1"
        )

    def test_checkout_invalid_plan_400(self):
        response = self.client.post(MP_CHECKOUT_URL, {"plan": "free"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_checkout_unauthenticated_401(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(MP_CHECKOUT_URL, {"plan": "pro"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    @patch("apps.payments.services.stripe")
    def test_checkout_provider_failure_returns_502(self, mock_stripe):
        mock_stripe.checkout.Session.create.side_effect = Exception("stripe down")
        response = self.client.post(STRIPE_CHECKOUT_URL, {"plan": "pro"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_502_BAD_GATEWAY)


def _mp_signature(secret, data_id, req_id, ts):
    manifest = f"id:{data_id};request-id:{req_id};ts:{ts};"
    v1 = hmac.new(secret.encode(), manifest.encode(), hashlib.sha256).hexdigest()
    return f"ts={ts},v1={v1}"


class MercadoPagoWebhookViewTests(APITestCase):
    def setUp(self):
        self.user = make_user("mpwebhook@test.com")
        self.secret = "mpsecret"

    def _post(self, data_id="555", req_id="req-1", signature=None):
        sig = signature or _mp_signature(self.secret, data_id, req_id, "1700000000")
        body = json.dumps({"type": "payment", "data": {"id": data_id}})
        return self.client.post(
            f"{MP_WEBHOOK_URL}?data.id={data_id}&type=payment",
            data=body,
            content_type="application/json",
            HTTP_X_SIGNATURE=sig,
            HTTP_X_REQUEST_ID=req_id,
        )

    @patch("apps.payments.services.mercadopago")
    def test_valid_webhook_activates_pro(self, mock_mp):
        mock_mp.SDK.return_value.payment.return_value.get.return_value = {
            "response": {
                "status": "approved",
                "external_reference": str(self.user.id),
                "id": 555,
            }
        }
        with self.settings(MERCADOPAGO_WEBHOOK_SECRET=self.secret):
            response = self._post()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_pro)

    @patch("apps.payments.services.mercadopago")
    def test_duplicate_webhook_is_idempotent(self, mock_mp):
        mock_mp.SDK.return_value.payment.return_value.get.return_value = {
            "response": {
                "status": "approved",
                "external_reference": str(self.user.id),
                "id": 555,
            }
        }
        with self.settings(MERCADOPAGO_WEBHOOK_SECRET=self.secret):
            self._post()
            first_end = Subscription.objects.get(user=self.user).current_period_end
            self._post()
        final_end = Subscription.objects.get(user=self.user).current_period_end
        self.assertEqual(final_end, first_end)
        self.assertEqual(Subscription.objects.filter(user=self.user).count(), 1)

    def test_invalid_signature_returns_400(self):
        with self.settings(MERCADOPAGO_WEBHOOK_SECRET=self.secret):
            response = self._post(signature="ts=1700000000,v1=deadbeef")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_pro)


class StripeWebhookViewTests(APITestCase):
    def setUp(self):
        self.user = make_user("stripewebhook@test.com")

    @patch("apps.payments.services.stripe")
    def test_valid_webhook_activates_pro(self, mock_stripe):
        mock_stripe.Webhook.construct_event.return_value = {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "client_reference_id": str(self.user.id),
                    "subscription": "sub_1",
                }
            },
        }
        response = self.client.post(
            STRIPE_WEBHOOK_URL,
            data=b"{}",
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="t=1,v1=x",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_pro)

    @patch("apps.payments.services.stripe")
    def test_invalid_signature_returns_400(self, mock_stripe):
        mock_stripe.Webhook.construct_event.side_effect = Exception("bad sig")
        response = self.client.post(
            STRIPE_WEBHOOK_URL,
            data=b"{}",
            content_type="application/json",
            HTTP_STRIPE_SIGNATURE="bad",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_pro)


# ---------------------------------------------------------------------------
# Plan limit wiring: a Pro subscription lifts the scanner's free-tier cap.
# ---------------------------------------------------------------------------

SCAN_URL = "/api/scanner/analyze/"
VALID_SCAN_PAYLOAD = {"image_base64": "aGVsbG8=", "media_type": "image/jpeg"}


def _mock_scan(*, user, image_base64, media_type="image/jpeg", idempotency_key=None):
    from apps.scanner.models import ScanEntry

    return ScanEntry.objects.create(
        user=user,
        product_name="Mock",
        verdict=ScanEntry.VERDICT_OK,
        analysis_text="ok",
        idempotency_key=idempotency_key,
    )


class PlanLimitIntegrationTests(APITestCase):
    def setUp(self):
        from apps.payments.services import activate_pro

        self.free_user = make_user("free@test.com")
        self.pro_user = make_user("pro@test.com")
        activate_pro(
            user=self.pro_user,
            payment_method=Subscription.PAYMENT_STRIPE,
            external_subscription_id="sub_pro",
        )
        self.pro_user.refresh_from_db()

    def _fill_scans(self, user, count):
        from apps.scanner.models import ScanEntry

        for _ in range(count):
            ScanEntry.objects.create(
                user=user,
                product_name="x",
                verdict=ScanEntry.VERDICT_OK,
                analysis_text="x",
            )

    @patch("apps.scanner.views.analyze_scan_image", side_effect=_mock_scan)
    def test_free_user_blocked_at_ten(self, _mock):
        self._fill_scans(self.free_user, 10)
        self.client.force_authenticate(user=self.free_user)
        response = self.client.post(SCAN_URL, VALID_SCAN_PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    @patch("apps.scanner.views.analyze_scan_image", side_effect=_mock_scan)
    def test_pro_user_unlimited(self, _mock):
        self._fill_scans(self.pro_user, 15)
        self.client.force_authenticate(user=self.pro_user)
        response = self.client.post(SCAN_URL, VALID_SCAN_PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
