import logging

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .models import User

logger = logging.getLogger(__name__)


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
        subject="Restablecé tu contraseña — Root",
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
