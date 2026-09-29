import logging

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from google.auth.exceptions import TransportError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from .models import User
from .tokens import email_confirmation_token_generator

logger = logging.getLogger(__name__)


class GoogleAuthenticationError(Exception):
    """Raised when a Google credential cannot be trusted."""


class GoogleAuthenticationUnavailable(GoogleAuthenticationError):
    """Raised when Google authentication cannot be reached or configured."""


def authenticate_google_user(*, credential):
    """Verify a Google ID token and return the matching local user."""
    if not settings.GOOGLE_CLIENT_ID:
        logger.error("google_auth.missing_client_id")
        raise GoogleAuthenticationUnavailable(
            "Google authentication is not configured."
        )

    try:
        claims = google_id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID,
        )
    except TransportError as exc:
        logger.warning("google_auth.provider_unavailable")
        raise GoogleAuthenticationUnavailable(
            "Google authentication is temporarily unavailable."
        ) from exc
    except ValueError as exc:
        logger.info("google_auth.invalid_credential")
        raise GoogleAuthenticationError("Invalid Google credential.") from exc

    email = claims.get("email")
    if not email or claims.get("email_verified") is not True:
        raise GoogleAuthenticationError("Google email is not verified.")

    name = (claims.get("name") or email.split("@", 1)[0]).strip()
    user = User.objects.filter(email__iexact=email).first()
    if user is None:
        user = User.objects.create_user(
            email=email,
            name=name,
            password=None,
            is_email_verified=True,
        )
        logger.info("google_auth.user_created user_id=%s", user.pk)
        return user

    update_fields = []
    if not user.is_email_verified:
        user.is_email_verified = True
        update_fields.append("is_email_verified")
    if not user.name and name:
        user.name = name
        update_fields.append("name")
    if update_fields:
        user.save(update_fields=update_fields)

    logger.info("google_auth.success user_id=%s", user.pk)
    return user


def send_email_confirmation(*, user):
    """Email ``user`` a link to confirm their address after registration.

    Builds a single-use token via :data:`email_confirmation_token_generator`
    and points it at the frontend confirm page, which reads ``uid``/``token``
    from the querystring and POSTs them to /api/auth/confirm-email/.
    """
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = email_confirmation_token_generator.make_token(user)
    confirm_link = f"{settings.FRONTEND_EMAIL_CONFIRM_URL}?uid={uidb64}&token={token}"

    send_mail(
        subject="Confirmá tu email · OKroot",
        message=(
            f"Hola {user.name},\n\n"
            "¡Bienvenido/a a OKroot! Para activar tu cuenta confirmá tu email "
            f"entrando a este link:\n\n{confirm_link}\n\n"
            "El link vence en 24 horas. Si no creaste esta cuenta, ignorá "
            "este mensaje."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    logger.info("email_confirmation.sent user_id=%s", user.pk)


def confirm_email(*, uidb64, token):
    """Validate ``token`` for the user in ``uidb64`` and mark the email verified.

    Returns the user on success. The flow is idempotent: a user whose email is
    already verified is returned without re-checking the token, so a repeated
    click (or a stale-but-already-used link) still yields 200. Returns ``None``
    when the uid is malformed, the user is gone, or the token is invalid/expired
    — the view turns that into a 400.
    """
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None

    if user.is_email_verified:
        logger.info("email_confirmation.already_verified user_id=%s", user.pk)
        return user

    if not email_confirmation_token_generator.check_token(user, token):
        return None

    user.is_email_verified = True
    user.save(update_fields=["is_email_verified"])
    logger.info("email_confirmation.success user_id=%s", user.pk)
    return user


def request_password_reset(*, email):
    """Send a password reset email if an active account matches ``email``.

    Returns nothing and never reveals whether the email exists — the view
    always responds 200 so the endpoint can't be used to enumerate accounts.
    """
    user = User.objects.filter(email__iexact=email, is_active=True).first()
    if user is None:
        logger.info("password_reset.request.no_match")
        return

    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    reset_link = f"{settings.FRONTEND_PASSWORD_RESET_URL}?uid={uidb64}&token={token}"

    send_mail(
        subject="Restablecé tu contraseña · OKroot",
        message=(
            f"Hola {user.name},\n\n"
            "Recibimos un pedido para restablecer tu contraseña. Entrá a este "
            f"link para elegir una nueva:\n\n{reset_link}\n\n"
            "Si no fuiste vos, ignorá este mensaje y tu contraseña seguirá igual."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    logger.info("password_reset.request.sent user_id=%s", user.pk)


def confirm_password_reset(*, uidb64, token, new_password):
    """Validate ``token`` for the user encoded in ``uidb64`` and set the password.

    Returns the updated user on success, or ``None`` if the uid is malformed,
    the user no longer exists, or the token is invalid/expired. Setting the
    password rotates the token, so each reset link works only once.
    """
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None

    if not default_token_generator.check_token(user, token):
        return None

    user.set_password(new_password)
    user.save(update_fields=["password"])
    logger.info("password_reset.confirm.success user_id=%s", user.pk)
    return user
