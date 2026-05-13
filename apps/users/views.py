import io

from django.conf import settings
from django.contrib.auth import authenticate
from django.core.management import call_command
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import (  # noqa: F401 — re-exported for urls
    TokenRefreshView,
)

from .models import UserTrigger
from .serializers import (
    EmptyDataResponseSerializer,
    ErrorResponseSerializer,
    LoginSerializer,
    LogoutSerializer,
    OnboardingSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    TokenResponseSerializer,
    UserProfileResponseSerializer,
    UserProfileSerializer,
    UserTriggerSerializer,
)
from .utils import calculate_calorie_target, calculate_tdee


def _token_response(user):
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserProfileSerializer(user).data,
    }


class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterSerializer,
        responses={201: TokenResponseSerializer, 400: ErrorResponseSerializer},
        summary="Register a new user",
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Registration failed", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = serializer.save()
        return Response(_token_response(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        request=LoginSerializer,
        responses={
            200: TokenResponseSerializer,
            400: ErrorResponseSerializer,
            401: ErrorResponseSerializer,
        },
        summary="Log in with email and password",
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid request", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response(
                {
                    "error": "Invalid credentials",
                    "detail": "Email or password is incorrect.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )
        return Response(_token_response(user))


class LogoutView(APIView):
    @extend_schema(
        request=LogoutSerializer,
        responses={200: EmptyDataResponseSerializer, 400: ErrorResponseSerializer},
        summary="Log out and blacklist refresh token",
    )
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {
                    "error": "Refresh token required",
                    "detail": "Provide 'refresh' in request body.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as e:
            return Response(
                {"error": "Invalid token", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"data": None, "message": "Logged out successfully."})


class MeView(APIView):
    @extend_schema(
        responses={200: UserProfileResponseSerializer, 401: ErrorResponseSerializer},
        summary="Get current user profile",
    )
    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response({"data": serializer.data, "message": "User profile retrieved."})


class ProfileUpdateView(APIView):
    @extend_schema(
        request=ProfileUpdateSerializer,
        responses={
            200: UserProfileResponseSerializer,
            400: ErrorResponseSerializer,
            401: ErrorResponseSerializer,
        },
        summary="Update current user profile",
    )
    def patch(self, request):
        serializer = ProfileUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = serializer.save()
        return Response(
            {
                "data": UserProfileSerializer(user).data,
                "message": "Profile updated successfully.",
            }
        )


class UserTriggerListCreateView(APIView):
    def get(self, request):
        triggers = UserTrigger.objects.filter(user=request.user)
        return Response({
            "data": UserTriggerSerializer(triggers, many=True, context={"request": request}).data,
            "message": "Triggers retrieved.",
        })

    def post(self, request):
        serializer = UserTriggerSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer.save()
        return Response(
            {"data": serializer.data, "message": "Trigger created."},
            status=status.HTTP_201_CREATED,
        )


class UserTriggerDeleteView(APIView):
    def delete(self, request, pk):
        trigger = get_object_or_404(UserTrigger, pk=pk, user=request.user)
        trigger.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class InitView(APIView):
    """Temporary bootstrap endpoint. Runs migrate + collectstatic in-process.

    Gated by a shared secret in the `X-Init-Token` header, compared against the
    `INIT_TOKEN` env var. Disabled (returns 404) if `INIT_TOKEN` is unset or empty.
    Remove this view, its URL, and the env var after the first successful prod
    deploy.
    """

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [AnonRateThrottle]

    def post(self, request):
        expected = getattr(settings, "INIT_TOKEN", "") or ""
        if not expected:
            return Response(
                {"error": "Not found", "detail": "Init endpoint disabled."},
                status=status.HTTP_404_NOT_FOUND,
            )
        provided = request.headers.get("X-Init-Token", "")
        if not provided or provided != expected:
            return Response(
                {"error": "Unauthorized", "detail": "Invalid or missing init token."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        out = io.StringIO()
        try:
            call_command("migrate", "--noinput", stdout=out, stderr=out)
            call_command("collectstatic", "--noinput", stdout=out, stderr=out)
        except Exception as exc:  # noqa: BLE001 — surface any management-command error
            return Response(
                {"error": "Init failed", "detail": str(exc), "log": out.getvalue()},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response(
            {"status": "migrations completed", "log": out.getvalue()},
            status=status.HTTP_200_OK,
        )


class OnboardingView(APIView):
    @extend_schema(
        request=OnboardingSerializer,
        responses={
            200: UserProfileResponseSerializer,
            400: ErrorResponseSerializer,
            401: ErrorResponseSerializer,
        },
        summary="Complete nutritional onboarding",
    )
    def post(self, request):
        serializer = OnboardingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid data", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        data = serializer.validated_data
        user = request.user

        for field, value in data.items():
            setattr(user, field, value)

        user.tdee_kcal = calculate_tdee(
            user.weight_kg,
            user.height_cm,
            user.age,
            user.activity_level,
        )
        user.daily_calorie_target = calculate_calorie_target(
            user.tdee_kcal, user.fit_goal
        )
        user.onboarding_complete = True
        user.save()

        return Response(
            {
                "data": UserProfileSerializer(user).data,
                "message": "Onboarding complete.",
            }
        )
